"""
Control Contracts

Pydantic models for HVAC control actions sent from Agent Service
to Simulation Service via REST API.
"""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field

from .metrics import HVACMode


class SetpointCommand(BaseModel):
    """A single thermostat setpoint command for one zone."""

    zone_name: str = Field(..., description="Target zone identifier")
    cooling_setpoint_c: Optional[float] = Field(
        None, ge=10.0, le=35.0, description="Cooling setpoint (°C)"
    )
    heating_setpoint_c: Optional[float] = Field(
        None, ge=5.0, le=30.0, description="Heating setpoint (°C)"
    )


class ControlAction(BaseModel):
    """
    Validated HVAC control action produced by the Agent Service.
    Sent to Simulation Service via POST /internal/setpoints.
    """

    # Identifiers
    action_id: uuid.UUID = Field(default_factory=uuid.uuid4)
    simulation_id: uuid.UUID = Field(..., description="Parent simulation run")
    agent_decision_id: uuid.UUID = Field(..., description="Source AgentDecision ID")
    timestep: int = Field(..., ge=0, description="Timestep this action targets")

    # Setpoint commands — one per zone
    zone_setpoints: list[SetpointCommand] = Field(
        default_factory=list,
        description="Per-zone thermostat setpoint commands",
    )

    # Building-wide commands
    hvac_mode: Optional[HVACMode] = Field(None, description="Building-wide HVAC mode override")
    fan_speed_fraction: Optional[float] = Field(
        None, ge=0.0, le=1.0, description="Supply fan speed fraction (0=off, 1=full)"
    )
    ventilation_rate_fraction: Optional[float] = Field(
        None, ge=0.0, le=1.0, description="Fresh air fraction of supply air"
    )

    # Validation metadata
    is_validated: bool = Field(False, description="Whether the constraint validator approved this")
    constraint_violations_found: list[str] = Field(
        default_factory=list,
        description="Constraint violations detected (and corrected) by the validator",
    )

    # Timing
    created_at: datetime = Field(default_factory=datetime.utcnow)
    applied_at: Optional[datetime] = Field(None, description="When EnergyPlus confirmed the write")


class ActuatorState(BaseModel):
    """Current state of all EnergyPlus actuators — returned by Simulation Service."""

    simulation_id: uuid.UUID
    timestep: int
    zone_setpoints: dict[str, float] = Field(
        default_factory=dict,
        description="Zone name → active thermostat setpoint (°C)",
    )
    hvac_mode: HVACMode = Field(HVACMode.OFF)
    fan_speed_fraction: float = Field(0.0, ge=0.0, le=1.0)
    last_updated: datetime = Field(default_factory=datetime.utcnow)
