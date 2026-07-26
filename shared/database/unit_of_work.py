"""
Async Unit of Work Pattern

Manages transaction boundaries, auto-commit, and rollback for database operations.
"""

from __future__ import annotations

from types import TracebackType
from typing import Optional

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from shared.exceptions import DatabaseException
from shared.logging import get_logger

logger = get_logger("database.unit_of_work")


class UnitOfWork:
    """
    Async context manager managing SQLAlchemy session lifecycle and atomic commits/rollbacks.

    Usage:
        async with UnitOfWork(session_factory) as uow:
            repo = SimulationRepository(uow.session)
            await repo.add(item)
            # automatically commits on exit if no exception, rollbacks on error
    """

    def __init__(self, session_factory: async_sessionmaker[AsyncSession]) -> None:
        self._session_factory = session_factory
        self.session: Optional[AsyncSession] = None

    async def __aenter__(self) -> UnitOfWork:
        self.session = self._session_factory()
        return self

    async def __aexit__(
        self,
        exc_type: Optional[type[BaseException]],
        exc_val: Optional[BaseException],
        exc_tb: Optional[TracebackType],
    ) -> None:
        if self.session is None:
            return

        if exc_type is not None:
            await self.rollback()
            logger.warning("unit_of_work_rolled_back", error=str(exc_val))
        else:
            await self.commit()

        await self.session.close()
        self.session = None

    async def commit(self) -> None:
        """Explicitly commit transaction."""
        if self.session:
            try:
                await self.session.commit()
            except Exception as exc:
                await self.rollback()
                raise DatabaseException(f"Failed to commit transaction: {exc}") from exc

    async def rollback(self) -> None:
        """Explicitly rollback transaction."""
        if self.session:
            await self.session.rollback()
