"""Analytics Repository."""

import uuid
from typing import Optional, Sequence

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from shared.database import BaseRepository
from src.database.models import AnalyticsSnapshotORM


class AnalyticsRepository(BaseRepository[AnalyticsSnapshotORM, uuid.UUID]):
    """Repository for AnalyticsSnapshotORM."""

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, AnalyticsSnapshotORM)

    async def get_latest_by_simulation(self, simulation_id: uuid.UUID) -> Optional[AnalyticsSnapshotORM]:
        stmt = (
            select(AnalyticsSnapshotORM)
            .where(AnalyticsSnapshotORM.simulation_id == simulation_id)
            .order_by(AnalyticsSnapshotORM.timestep.desc())
            .limit(1)
        )
        res = await self.session.execute(stmt)
        return res.scalars().first()
