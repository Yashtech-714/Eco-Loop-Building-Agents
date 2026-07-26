"""Memory Repository."""

import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from shared.database import BaseRepository
from src.database.models import MemorySnapshotORM


class MemoryRepository(BaseRepository[MemorySnapshotORM, uuid.UUID]):
    """Repository for MemorySnapshotORM entities."""

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, MemorySnapshotORM)
