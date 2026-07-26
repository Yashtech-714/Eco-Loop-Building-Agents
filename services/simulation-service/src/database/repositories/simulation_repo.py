"""
Simulation Run Repository

Repository implementing CRUD operations for `simulation_runs` using BaseRepository.
"""

from __future__ import annotations

import uuid
from typing import Optional, Sequence

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from shared.database import BaseRepository
from src.database.models import SimulationRunORM


class SimulationRepository(BaseRepository[SimulationRunORM, uuid.UUID]):
    """Repository for simulation run persistence."""

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, SimulationRunORM)

    async def get_latest_run(self) -> Optional[SimulationRunORM]:
        """Fetch most recent simulation run record."""
        stmt = select(SimulationRunORM).order_by(SimulationRunORM.wall_start_time.desc()).limit(1)
        result = await self.session.execute(stmt)
        return result.scalars().first()

    async def list_runs_by_status(self, status: str, limit: int = 50) -> Sequence[SimulationRunORM]:
        """Fetch simulation runs filtered by status."""
        stmt = (
            select(SimulationRunORM)
            .where(SimulationRunORM.status == status)
            .order_by(SimulationRunORM.wall_start_time.desc())
            .limit(limit)
        )
        result = await self.session.execute(stmt)
        return result.scalars().all()
