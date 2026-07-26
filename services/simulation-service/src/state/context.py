"""
Simulation Context & State Tracking

In-memory data structures holding runtime context, simulation state snapshots,
and live operational statistics for the active EnergyPlus simulation run.
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Optional

from shared.contracts.metrics import BuildingMetrics
from shared.contracts.simulation import SimulationMode, SimulationStatus
from shared.utils import utcnow


@dataclass
class RuntimeStatistics:
    """Live performance and execution statistics of the simulation engine."""

    total_timesteps: int = 0
    total_control_actions: int = 0
    failed_actuations: int = 0
    total_energy_kwh: float = 0.0
    peak_demand_w: float = 0.0
    avg_timestep_duration_ms: float = 0.0
    start_wall_time: datetime = field(default_factory=utcnow)
    last_update_wall_time: datetime = field(default_factory=utcnow)


@dataclass
class SimulationSnapshot:
    """Point-in-time state snapshot combining metrics, active setpoints, and statistics."""

    simulation_id: uuid.UUID
    timestep: int
    sim_time: datetime
    metrics: BuildingMetrics
    active_setpoints: Dict[str, float]
    hvac_mode: str
    stats: RuntimeStatistics
    captured_at: datetime = field(default_factory=utcnow)


class SimulationContext:
    """
    Active simulation execution context singleton held during an EnergyPlus run.
    Maintains thread-safe runtime state, mode, parameters, and current snapshot.
    """

    def __init__(
        self,
        simulation_id: uuid.UUID,
        mode: SimulationMode = SimulationMode.AI_OPTIMIZED,
        idf_path: str = "",
        epw_path: str = "",
        episode_duration_hours: int = 24,
        timesteps_per_hour: int = 4,
    ) -> None:
        self.simulation_id = simulation_id
        self.mode = mode
        self.idf_path = idf_path
        self.epw_path = epw_path
        self.episode_duration_hours = episode_duration_hours
        self.timesteps_per_hour = timesteps_per_hour

        self.status: SimulationStatus = SimulationStatus.IDLE
        self.current_timestep: int = 0
        self.current_sim_time: Optional[datetime] = None
        self.active_setpoints: Dict[str, float] = {}
        self.current_hvac_mode: str = "OFF"
        self.stats = RuntimeStatistics()

        self.latest_metrics: Optional[BuildingMetrics] = None
        self.error_message: Optional[str] = None

    def update_timestep(self, timestep: int, sim_time: datetime, metrics: BuildingMetrics) -> None:
        """Update context state with new timestep metrics."""
        self.current_timestep = timestep
        self.current_sim_time = sim_time
        self.latest_metrics = metrics
        self.stats.total_timesteps = timestep + 1
        self.stats.total_energy_kwh = metrics.cumulative_energy_kwh
        self.stats.last_update_wall_time = utcnow()

        if metrics.total_power_w > self.stats.peak_demand_w:
            self.stats.peak_demand_w = metrics.total_power_w

    def get_snapshot(self) -> Optional[SimulationSnapshot]:
        """Produce a complete SimulationSnapshot of current state."""
        if not self.latest_metrics or not self.current_sim_time:
            return None

        return SimulationSnapshot(
            simulation_id=self.simulation_id,
            timestep=self.current_timestep,
            sim_time=self.current_sim_time,
            metrics=self.latest_metrics,
            active_setpoints=dict(self.active_setpoints),
            hvac_mode=self.current_hvac_mode,
            stats=self.stats,
        )
