"""
Generic SQLAlchemy Repository Base Class

Provides standard CRUD, pagination, and lookup operations for SQLAlchemy models.
"""

from __future__ import annotations

from typing import Any, Generic, Optional, Sequence, TypeVar

from sqlalchemy import delete, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from shared.exceptions import DatabaseException, NotFoundError
from shared.interfaces.base import Repository

T = TypeVar("T", bound=Any)
ID = TypeVar("ID", bound=Any)


class BaseRepository(Repository[T, ID], Generic[T, ID]):
    """
    Generic SQLAlchemy async repository base implementation.

    Usage:
        class SimulationRepository(BaseRepository[SimulationORM, uuid.UUID]):
            def __init__(self, session: AsyncSession) -> None:
                super().__init__(session, SimulationORM)
    """

    def __init__(self, session: AsyncSession, model_cls: type[T]) -> None:
        self.session = session
        self.model_cls = model_cls

    async def get_by_id(self, entity_id: ID) -> Optional[T]:
        """Fetch model instance by primary key ID."""
        try:
            result = await self.session.get(self.model_cls, entity_id)
            return result
        except Exception as exc:
            raise DatabaseException(f"Failed to fetch {self.model_cls.__name__} by ID {entity_id}: {exc}") from exc

    async def get_by_id_or_raise(self, entity_id: ID) -> T:
        """Fetch model instance by ID or raise NotFoundError."""
        entity = await self.get_by_id(entity_id)
        if entity is None:
            raise NotFoundError(f"{self.model_cls.__name__} with ID {entity_id} not found.")
        return entity

    async def list_all(self, limit: int = 100, offset: int = 0) -> Sequence[T]:
        """List paginated entity records."""
        try:
            stmt = select(self.model_cls).limit(limit).offset(offset)
            result = await self.session.execute(stmt)
            return result.scalars().all()
        except Exception as exc:
            raise DatabaseException(f"Failed to list {self.model_cls.__name__} records: {exc}") from exc

    async def add(self, entity: T) -> T:
        """Add and flush new entity to database."""
        try:
            self.session.add(entity)
            await self.session.flush()
            return entity
        except Exception as exc:
            raise DatabaseException(f"Failed to add {self.model_cls.__name__}: {exc}") from exc

    async def update(self, entity: T) -> T:
        """Merge and flush updated entity."""
        try:
            merged = await self.session.merge(entity)
            await self.session.flush()
            return merged
        except Exception as exc:
            raise DatabaseException(f"Failed to update {self.model_cls.__name__}: {exc}") from exc

    async def delete(self, entity_id: ID) -> bool:
        """Delete entity by ID."""
        try:
            entity = await self.get_by_id(entity_id)
            if entity is None:
                return False
            await self.session.delete(entity)
            await self.session.flush()
            return True
        except Exception as exc:
            raise DatabaseException(f"Failed to delete {self.model_cls.__name__} ID {entity_id}: {exc}") from exc
