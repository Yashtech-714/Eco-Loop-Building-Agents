"""Reasoning Repository."""

import uuid
from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from shared.database import BaseRepository
from src.database.models import ReasoningTraceORM


class ReasoningRepository(BaseRepository[ReasoningTraceORM, uuid.UUID]):
    """Repository for ReasoningTraceORM entities."""

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, ReasoningTraceORM)

    async def get_by_decision_id(self, decision_id: uuid.UUID) -> Optional[ReasoningTraceORM]:
        stmt = select(ReasoningTraceORM).where(ReasoningTraceORM.decision_id == decision_id)
        res = await self.session.execute(stmt)
        return res.scalars().first()
