"""
Simulation Contracts

Pydantic models for simulation state, configuration, and lifecycle events.
Shared between: Simulation Service, Agent Service, Analytics Service, API Gateway.
"""

from __future__ import annotations

import uuid
from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class SimulationStatus(str, Enum):
    """Lifecycle states of a simulation run."""

    IDLE = "IDLE"
    STARTING = "STARTING"
    RUNNING = "RUNNING"
    PAUSED = "PAUSED"
    COMPLETING = "COMPLETING"
    COMPLETED = "COMPLETED"
    ERROR = "ERROR"


class SimulationMode(str, Enum):
    """Operating mode of the simulation."""

    AI_OPTIMIZED = "AI_OPTIMIZED"
    BASELINE = "BASELINE"


class SimulationConfig(BaseModel):
    """Configuration provided when starting a new simulation run."""

    model_config = {"frozen": True}

    # Required fields
    idf_path: str = Field(..., description="Path to the EnergyPlus IDF building model file")
    epw_path: str = Field(..., description="Path to the EnergyPlus EPW weather file")

    # Optional with defaults
    mode: SimulationMode = Field(SimulationMode.AI_OPTIMIZED, description="Simulation mode")
    episode_duration_hours: int = Field(24, ge=1, le=8760, description="Simulation duration in hours")
    timesteps_per_hour: int = Field(4, ge=1, le=60, description="EnergyPlus timesteps per hour")
    control_interval_seconds: int = Field(30, ge=5, description="AI control loop interval in seconds")

    # Metadata
    description: Optional[str] = Field(None, description="Human-readable description of this run")
    tags: list[str] = Field(default_factory=list, description="Tags for filtering/searching runs")


class SimulationState(BaseModel):
    """Runtime state of a running or completed simulation."""

    simulation_id: uuid.UUID = Field(default_factory=uuid.uuid4)
    status: SimulationStatus = Field(SimulationStatus.IDLE)
    mode: SimulationMode = Field(SimulationMode.AI_OPTIMIZED)

    # Timing
    current_timestep: int = Field(0, ge=0, description="Current EnergyPlus timestep index")
    sim_time: Optional[datetime] = Field(None, description="Current simulation clock time")
    wall_start_time: Optional[datetime] = Field(None, description="Wall clock start time")
    wall_end_time: Optional[datetime] = Field(None, description="Wall clock end time")

    # Configuration (snapshot of what was provided)
    idf_path: str = Field("")
    epw_path: str = Field("")
    episode_duration_hours: int = Field(24)
    timesteps_per_hour: int = Field(4)

    # Cumulative statistics
    total_energy_kwh: float = Field(0.0, ge=0.0, description="Total energy consumed (kWh)")
    total_control_steps: int = Field(0, ge=0, description="Number of AI decisions made")
    error_message: Optional[str] = Field(None, description="Error details if status is ERROR")


class SimulationSummary(BaseModel):
    """Lightweight summary of a completed simulation run — used in list responses."""

    simulation_id: uuid.UUID
    status: SimulationStatus
    mode: SimulationMode
    wall_start_time: Optional[datetime]
    wall_end_time: Optional[datetime]
    total_energy_kwh: float
    total_control_steps: int
    description: Optional[str]
    tags: list[str] = Field(default_factory=list)
