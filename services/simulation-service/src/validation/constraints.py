"""
HVAC & Simulation Constraint Validator

Validates thermostat setpoint requests against hardware physical constraints,
ASHRAE comfort limits, rate-of-change limits, and active simulation state checks.
"""

from __future__ import annotations

from typing import Dict, List, Tuple

from shared.contracts.control import ControlAction, SetpointCommand
from shared.exceptions import ConstraintViolationError, ValidationException
from shared.logging import get_logger

logger = get_logger("simulation.validation")


class HVACConstraintValidator:
    """Validates HVAC control actions and setpoints against physical & operational rules."""

    def __init__(
        self,
        min_cooling_c: float = 18.0,
        max_cooling_c: float = 30.0,
        min_heating_c: float = 10.0,
        max_heating_c: float = 26.0,
        max_rate_of_change_c: float = 3.0,
    ) -> None:
        self.min_cooling_c = min_cooling_c
        self.max_cooling_c = max_cooling_c
        self.min_heating_c = min_heating_c
        self.max_heating_c = max_heating_c
        self.max_rate_of_change_c = max_rate_of_change_c

    def validate_action(
        self, action: ControlAction, active_setpoints: Dict[str, float]
    ) -> Tuple[bool, List[str]]:
        """
        Validate a ControlAction against physical bounds and rate-of-change limits.
        Returns (is_valid, list_of_violations).
        """
        violations: List[str] = []

        for cmd in action.zone_setpoints:
            # 1. Bounds check
            if cmd.cooling_setpoint_c is not None:
                if cmd.cooling_setpoint_c < self.min_cooling_c or cmd.cooling_setpoint_c > self.max_cooling_c:
                    violations.append(
                        f"Cooling setpoint {cmd.cooling_setpoint_c}°C for zone '{cmd.zone_name}' "
                        f"out of range [{self.min_cooling_c}, {self.max_cooling_c}]"
                    )

            if cmd.heating_setpoint_c is not None:
                if cmd.heating_setpoint_c < self.min_heating_c or cmd.heating_setpoint_c > self.max_heating_c:
                    violations.append(
                        f"Heating setpoint {cmd.heating_setpoint_c}°C for zone '{cmd.zone_name}' "
                        f"out of range [{self.min_heating_c}, {self.max_heating_c}]"
                    )

            # 2. Rate of change check
            if cmd.cooling_setpoint_c is not None and cmd.zone_name in active_setpoints:
                prev_setpoint = active_setpoints[cmd.zone_name]
                delta = abs(cmd.cooling_setpoint_c - prev_setpoint)
                if delta > self.max_rate_of_change_c:
                    violations.append(
                        f"Setpoint change delta {delta:.1f}°C for zone '{cmd.zone_name}' "
                        f"exceeds max rate of change {self.max_rate_of_change_c}°C per step"
                    )

        if action.fan_speed_fraction is not None:
            if action.fan_speed_fraction < 0.0 or action.fan_speed_fraction > 1.0:
                violations.append(f"Fan speed fraction {action.fan_speed_fraction} out of bounds [0.0, 1.0]")

        is_valid = len(violations) == 0
        if not is_valid:
            logger.warning("action_validation_violations_found", violations=violations)

        return is_valid, violations
