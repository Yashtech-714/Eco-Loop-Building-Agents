"""
Decision Repository

Repository providing persistence for agent decisions using BaseRepository.
"""

from __future__ import annotations

import uuid
from typing import Optional, Sequence

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from shared.database import BaseRepository
from src.database.models import AgentDecisionORM


class DecisionRepository(BaseRepository[AgentDecisionORM, uuid.UUID]):
    """Repository for AgentDecisionORM entities."""

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, AgentDecisionORM)

    async def get_latest_by_simulation(self, simulation_id: uuid.UUID) -> Optional[AgentDecisionORM]:
        """Fetch most recent decision record for a simulation."""
        stmt = (
            select(AgentDecisionORM)
            .where(AgentDecisionORM.simulation_id == simulation_id)
            .order_by(AgentDecisionORM.created_at.desc())
            .limit(1)
        )
        res = await self.session.execute(stmt)
        return res.scalars().first()

    async def list_by_simulation(self, simulation_id: uuid.UUID, limit: int = 50) -> Sequence[AgentDecisionORM]:
        """List recent decisions for a simulation."""
        stmt = (
            select(AgentDecisionORM)
            .where(AgentDecisionORM.simulation_id == simulation_id)
            .order_by(AgentDecisionORM.created_at.desc())
            .limit(limit)
        )
        res = await self.session.execute(stmt)
        return res.scalars().all()
