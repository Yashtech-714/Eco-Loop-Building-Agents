"""
SQLAlchemy Database Connection & Session Factory

Provides async SQLAlchemy engine initialization, session factory creation,
and connection pool health checking.
"""

from __future__ import annotations

from typing import AsyncGenerator, Optional

from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase

from shared.exceptions import DatabaseException
from shared.logging import get_logger

logger = get_logger("database.connection")


class BaseORMModel(DeclarativeBase):
    """Base declarative class for all SQLAlchemy ORM models across services."""

    pass


class DatabaseManager:
    """Async database manager wrapping SQLAlchemy AsyncEngine and sessionmaker."""

    def __init__(
        self,
        db_url: str = "sqlite+aiosqlite:///:memory:",
        pool_size: int = 10,
        max_overflow: int = 20,
        echo: bool = False,
    ) -> None:
        self._db_url = db_url
        self._pool_size = pool_size
        self._max_overflow = max_overflow
        self._echo = echo

        self._engine: Optional[AsyncEngine] = None
        self._session_factory: Optional[async_sessionmaker[AsyncSession]] = None

    async def initialize(self) -> None:
        """Create async engine and session factory."""
        if self._engine is not None:
            return

        try:
            kwargs = {"echo": self._echo, "future": True}
            
            # SQLite does not support pool_size/max_overflow
            if "sqlite" not in self._db_url:
                kwargs["pool_size"] = self._pool_size
                kwargs["max_overflow"] = self._max_overflow

            self._engine = create_async_engine(self._db_url, **kwargs)
            self._session_factory = async_sessionmaker(
                bind=self._engine,
                expire_on_commit=False,
                class_=AsyncSession,
            )
            logger.info("database_engine_initialized", url=self._db_url.split("@")[-1])
        except Exception as exc:
            logger.error("database_initialization_failed", error=str(exc))
            raise DatabaseException(f"Failed to initialize database engine: {exc}") from exc

    def get_session_factory(self) -> async_sessionmaker[AsyncSession]:
        """Return the async session factory."""
        if self._session_factory is None:
            raise DatabaseException("DatabaseManager is not initialized. Call initialize() first.")
        return self._session_factory

    async def get_session(self) -> AsyncGenerator[AsyncSession, None]:
        """FastAPI dependency session generator."""
        session_factory = self.get_session_factory()
        async with session_factory() as session:
            try:
                yield session
            except Exception:
                await session.rollback()
                raise

    async def check_health(self) -> bool:
        """Check database connection health."""
        if self._engine is None:
            return False
        try:
            async with self._engine.connect() as conn:
                from sqlalchemy import text
                await conn.execute(text("SELECT 1"))
            return True
        except Exception as exc:
            logger.warning("database_health_check_failed", error=str(exc))
            return False

    async def close(self) -> None:
        """Dispose database engine pool."""
        if self._engine:
            await self._engine.dispose()
            self._engine = None
            self._session_factory = None
            logger.info("database_engine_disposed")
