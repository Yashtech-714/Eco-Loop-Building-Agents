"""
Summary Repository

Repository for persisting simulation summaries.
"""

from __future__ import annotations

import uuid
from typing import Optional

from sqlalchemy.ext.asyncio import AsyncSession

from shared.database import BaseRepository
from src.database.models import SimulationSummaryORM


class SummaryRepository(BaseRepository[SimulationSummaryORM, uuid.UUID]):
    """Repository for simulation run summaries."""

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, SimulationSummaryORM)
