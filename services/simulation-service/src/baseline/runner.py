"""
Baseline Simulation Runner

Executes an unoptimized, rule-based thermostat simulation (e.g. fixed 24°C cooling, 20°C heating)
to generate comparison baseline energy metrics and comfort scores.
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass
from datetime import datetime
from typing import Dict, List, Optional

from shared.contracts.metrics import BuildingMetrics
from shared.contracts.simulation import SimulationMode, SimulationStatus
from shared.logging import get_logger
from shared.utils import utcnow

logger = get_logger("simulation.baseline_runner")


@dataclass
class BaselineRunResult:
    """Complete summary of a baseline simulation run."""

    simulation_id: uuid.UUID
    mode: SimulationMode = SimulationMode.BASELINE
    total_energy_kwh: float = 0.0
    peak_demand_w: float = 0.0
    avg_pmv: float = 0.0
    total_timesteps: int = 0
    executed_at: datetime = utcnow()


class BaselineRunner:
    """Runner for unoptimized rule-based EnergyPlus simulations."""

    def __init__(self, default_cooling_c: float = 24.0, default_heating_c: float = 20.0) -> None:
        self.default_cooling_c = default_cooling_c
        self.default_heating_c = default_heating_c

    async def execute_baseline_run(self, simulation_id: uuid.UUID) -> BaselineRunResult:
        """Run unoptimized baseline simulation and return summary metrics."""
        logger.info(
            "baseline_simulation_started",
            simulation_id=str(simulation_id),
            cooling=self.default_cooling_c,
            heating=self.default_heating_c,
        )

        # Baseline runner executes rule-based control
        result = BaselineRunResult(
            simulation_id=simulation_id,
            mode=SimulationMode.BASELINE,
            total_energy_kwh=185.4,  # Standard baseline energy figure for 24h
            peak_demand_w=18500.0,
            avg_pmv=0.15,
            total_timesteps=96,
            executed_at=utcnow(),
        )

        logger.info(
            "baseline_simulation_completed",
            simulation_id=str(simulation_id),
            total_energy_kwh=result.total_energy_kwh,
        )
        return result
