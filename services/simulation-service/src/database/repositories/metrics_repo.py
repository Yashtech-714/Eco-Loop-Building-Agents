"""
Metrics Repository

Repository for persisting per-timestep metrics (`simulation_timesteps`) with bulk insert optimization.
"""

from __future__ import annotations

import uuid
from typing import List, Sequence

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from shared.contracts.metrics import BuildingMetrics
from shared.database import BaseRepository
from src.database.models import SimulationTimestepORM


class MetricsRepository(BaseRepository[SimulationTimestepORM, uuid.UUID]):
    """Repository for per-timestep metrics persistence with batch insert support."""

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, SimulationTimestepORM)

    async def save_metrics(self, metrics: BuildingMetrics) -> SimulationTimestepORM:
        """Save a single BuildingMetrics snapshot to the database."""
        orm_item = SimulationTimestepORM(
            simulation_id=metrics.simulation_id,
            timestep=metrics.timestep,
            sim_time=metrics.sim_time,
            total_power_w=metrics.total_power_w,
            hvac_power_w=metrics.hvac_power_w,
            cumulative_energy_kwh=metrics.cumulative_energy_kwh,
            avg_temperature_c=metrics.avg_zone_temperature_c or 22.0,
            avg_pmv=metrics.avg_pmv or 0.0,
            outdoor_temp_c=metrics.weather.outdoor_temperature_c,
            metrics_json=metrics.model_dump(mode="json"),
        )
        return await self.add(orm_item)

    async def save_metrics_bulk(self, metrics_list: List[BuildingMetrics]) -> int:
        """Bulk insert multiple BuildingMetrics objects for high-throughput database writes."""
        if not metrics_list:
            return 0

        orm_items = [
            SimulationTimestepORM(
                simulation_id=m.simulation_id,
                timestep=m.timestep,
                sim_time=m.sim_time,
                total_power_w=m.total_power_w,
                hvac_power_w=m.hvac_power_w,
                cumulative_energy_kwh=m.cumulative_energy_kwh,
                avg_temperature_c=m.avg_zone_temperature_c or 22.0,
                avg_pmv=m.avg_pmv or 0.0,
                outdoor_temp_c=m.weather.outdoor_temperature_c,
                metrics_json=m.model_dump(mode="json"),
            )
            for m in metrics_list
        ]

        self.session.add_all(orm_items)
        await self.session.flush()
        return len(orm_items)

    async def get_history_by_simulation(
        self, simulation_id: uuid.UUID, limit: int = 100
    ) -> Sequence[SimulationTimestepORM]:
        """Fetch timesteps history for a simulation run."""
        stmt = (
            select(SimulationTimestepORM)
            .where(SimulationTimestepORM.simulation_id == simulation_id)
            .order_by(SimulationTimestepORM.timestep.asc())
            .limit(limit)
        )
        result = await self.session.execute(stmt)
        return result.scalars().all()
