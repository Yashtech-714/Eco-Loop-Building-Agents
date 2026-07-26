"""
Planning Engine

Analyzes active building state, time-of-day, occupancy, and PMV comfort scores to prioritize
agent optimization objectives (`MINIMIZE_ENERGY`, `MAINTAIN_COMFORT`, `REDUCE_PEAK_DEMAND`, etc.).
"""

from __future__ import annotations

from typing import List

from shared.contracts.agent import AgentObjective
from shared.contracts.metrics import BuildingMetrics
from shared.logging import get_logger

logger = get_logger("agent.planner")


class Planner:
    """Planner engine prioritizing objectives based on time-of-day and building telemetry."""

    def prioritize_objectives(self, metrics: BuildingMetrics) -> List[AgentObjective]:
        """Determine active optimization objectives for the current timestep."""
        objectives: List[AgentObjective] = []

        # 1. Check Emergency Comfort Override (PMV > |1.5|)
        avg_pmv = metrics.avg_pmv if metrics.avg_pmv is not None else 0.0
        if abs(avg_pmv) > 1.5:
            logger.warning("emergency_comfort_override_triggered", pmv=avg_pmv)
            return [AgentObjective.EMERGENCY_COMFORT, AgentObjective.MAINTAIN_COMFORT]

        # 2. Time-of-day logic (assuming sim_time)
        hour = metrics.sim_time.hour if metrics.sim_time else 12

        if 6 <= hour < 9:
            # Pre-occupancy conditioning
            objectives.extend([AgentObjective.PRE_CONDITION, AgentObjective.MAINTAIN_COMFORT])
        elif 9 <= hour < 17:
            # Peak office occupancy hours: Balance Comfort & Energy & Peak Demand
            objectives.extend([
                AgentObjective.MAINTAIN_COMFORT,
                AgentObjective.MINIMIZE_ENERGY,
                AgentObjective.REDUCE_PEAK_DEMAND,
            ])
        else:
            # Off-peak / Night hours: Maximize Energy Reduction
            objectives.extend([AgentObjective.MINIMIZE_ENERGY])

        return objectives
