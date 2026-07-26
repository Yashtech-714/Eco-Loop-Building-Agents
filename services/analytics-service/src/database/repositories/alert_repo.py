"""Alert Repository."""

import uuid
from typing import Sequence

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from shared.database import BaseRepository
from src.database.models import AlertORM


class AlertRepository(BaseRepository[AlertORM, uuid.UUID]):
    """Repository for AlertORM."""

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, AlertORM)

    async def list_by_simulation(self, simulation_id: uuid.UUID, limit: int = 50) -> Sequence[AlertORM]:
        stmt = (
            select(AlertORM)
            .where(AlertORM.simulation_id == simulation_id)
            .order_by(AlertORM.created_at.desc())
            .limit(limit)
        )
        res = await self.session.execute(stmt)
        return res.scalars().all()
