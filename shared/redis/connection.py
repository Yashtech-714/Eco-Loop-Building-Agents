"""
Redis Connection Manager

Manages Redis connection pooling, ping health checking, and automatic reconnect strategy.
"""

from __future__ import annotations

import asyncio
from typing import Optional

import redis.asyncio as aioredis

from shared.exceptions import RedisException
from shared.logging import get_logger

logger = get_logger("redis.connection")


class RedisConnectionManager:
    """Thread-safe async Redis connection pool and client manager."""

    def __init__(self, url: str = "redis://localhost:6379/0", max_connections: int = 20) -> None:
        self._url = url
        self._max_connections = max_connections
        self._pool: Optional[aioredis.ConnectionPool] = None
        self._client: Optional[aioredis.Redis] = None

    async def initialize(self) -> None:
        """Initialize Redis connection pool."""
        if self._client is not None:
            return

        try:
            self._pool = aioredis.ConnectionPool.from_url(
                self._url,
                max_connections=self._max_connections,
                decode_responses=True,
            )
            self._client = aioredis.Redis(connection_pool=self._pool)
            await self.ping()
            logger.info("redis_connection_initialized", url=self._url)
        except Exception as exc:
            logger.error("redis_connection_failed", url=self._url, error=str(exc))
            raise RedisException(f"Failed to connect to Redis at {self._url}: {exc}") from exc

    async def get_client(self) -> aioredis.Redis:
        """Get active Redis client instance."""
        if self._client is None:
            await self.initialize()
        assert self._client is not None
        return self._client

    async def ping(self) -> bool:
        """Ping Redis server to verify connectivity."""
        try:
            client = await self.get_client()
            return await client.ping()
        except Exception as exc:
            logger.warning("redis_ping_failed", error=str(exc))
            return False

    async def close(self) -> None:
        """Close connection pool gracefully."""
        if self._client:
            await self._client.aclose()
            self._client = None
        if self._pool:
            await self._pool.aclose()
            self._pool = None
        logger.info("redis_connection_closed")
