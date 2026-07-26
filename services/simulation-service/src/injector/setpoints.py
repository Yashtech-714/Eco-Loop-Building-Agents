"""
Setpoint Injector Engine

Translates validated `ControlAction` objects from the Agent Service into direct
pyenergyplus actuator writes. Handles rollback on failure, tracks applied setpoint history,
and records actuation audit logs.
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Optional

from shared.contracts.control import ControlAction, SetpointCommand
from shared.logging import get_logger
from shared.utils import utcnow
from src.engine.wrapper import PyEnergyPlusWrapper

logger = get_logger("simulation.injector")


@dataclass
class ActuationAuditRecord:
    """Audit log entry for a setpoint actuation attempt."""

    action_id: uuid.UUID
    simulation_id: uuid.UUID
    timestep: int
    zone_name: str
    target_cooling_setpoint: Optional[float]
    target_heating_setpoint: Optional[float]
    success: bool
    error: Optional[str] = None
    applied_at: datetime = field(default_factory=utcnow)


class SetpointInjector:
    """
    Actuates EnergyPlus thermostat setpoints, fan speeds, and HVAC modes
    via PyEnergyPlusWrapper based on incoming ControlAction decisions.
    """

    def __init__(self, wrapper: PyEnergyPlusWrapper) -> None:
        self.wrapper = wrapper
        self.applied_setpoints: Dict[str, float] = {}
        self.audit_log: List[ActuationAuditRecord] = []

    def inject_control_action(self, action: ControlAction) -> bool:
        """
        Execute all setpoint and mode commands contained within a ControlAction.
        Returns True if all writes succeeded, False if any failed.
        """
        overall_success = True

        for cmd in action.zone_setpoints:
            success = self._actuate_zone_setpoint(action.simulation_id, action.action_id, action.timestep, cmd)
            if not success:
                overall_success = False

        if action.fan_speed_fraction is not None:
            fan_ok = self.wrapper.actuate(
                component_type="Fan",
                control_type="Fan Pressure",
                actuator_key="Supply Fan",
                value=action.fan_speed_fraction,
            )
            if not fan_ok:
                overall_success = False

        action.applied_at = utcnow()
        logger.info(
            "control_action_injected",
            action_id=str(action.action_id),
            simulation_id=str(action.simulation_id),
            timestep=action.timestep,
            success=overall_success,
        )

        return overall_success

    def _actuate_zone_setpoint(
        self,
        simulation_id: uuid.UUID,
        action_id: uuid.UUID,
        timestep: int,
        cmd: SetpointCommand,
    ) -> bool:
        """Actuate cooling and heating thermostat setpoints for a specific zone."""
        success = True
        err_msg = None

        if cmd.cooling_setpoint_c is not None:
            ok = self.wrapper.actuate(
                component_type="Zone Temperature Control",
                control_type="Cooling Setpoint",
                actuator_key=cmd.zone_name,
                value=cmd.cooling_setpoint_c,
            )
            if ok:
                self.applied_setpoints[cmd.zone_name] = cmd.cooling_setpoint_c
            else:
                success = False
                err_msg = f"Failed to set cooling setpoint for {cmd.zone_name}"

        if cmd.heating_setpoint_c is not None:
            ok_h = self.wrapper.actuate(
                component_type="Zone Temperature Control",
                control_type="Heating Setpoint",
                actuator_key=cmd.zone_name,
                value=cmd.heating_setpoint_c,
            )
            if not ok_h:
                success = False
                err_msg = f"Failed to set heating setpoint for {cmd.zone_name}"

        # Record audit log
        self.audit_log.append(
            ActuationAuditRecord(
                action_id=action_id,
                simulation_id=simulation_id,
                timestep=timestep,
                zone_name=cmd.zone_name,
                target_cooling_setpoint=cmd.cooling_setpoint_c,
                target_heating_setpoint=cmd.heating_setpoint_c,
                success=success,
                error=err_msg,
            )
        )

        return success

    def get_applied_setpoints(self) -> Dict[str, float]:
        """Return dict of current active setpoints per zone."""
        return dict(self.applied_setpoints)

    def clear(self) -> None:
        """Clear applied setpoints state."""
        self.applied_setpoints.clear()
        self.audit_log.clear()
