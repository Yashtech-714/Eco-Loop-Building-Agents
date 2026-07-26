"""
Analytics Redis Cache Manager

Provides caching for latest KPISnapshot, DashboardRecord, and Alert list with TTL expiry.
"""

from __future__ import annotations

from typing import Any, Optional

from shared.contracts.analytics import DashboardRecord, KPISnapshot
from shared.logging import get_logger
from shared.redis.connection import RedisConnectionManager

logger = get_logger("analytics.cache")


class AnalyticsCache:
    """Redis cache manager for fast analytics lookups."""

    def __init__(self, connection_manager: RedisConnectionManager, ttl_seconds: int = 300) -> None:
        self.connection_manager = connection_manager
        self.ttl_seconds = ttl_seconds

    async def cache_kpi_snapshot(self, snapshot: KPISnapshot) -> None:
        """Cache latest KPISnapshot in Redis."""
        try:
            client = await self.connection_manager.get_client()
            key = f"analytics:kpi:{snapshot.simulation_id}"
            await client.set(key, snapshot.model_dump_json(), ex=self.ttl_seconds)
        except Exception as exc:
            logger.warning("failed_to_cache_kpi_snapshot", error=str(exc))

    async def get_kpi_snapshot(self, simulation_id: Any) -> Optional[KPISnapshot]:
        """Retrieve cached KPISnapshot."""
        try:
            client = await self.connection_manager.get_client()
            key = f"analytics:kpi:{simulation_id}"
            data = await client.get(key)
            if data:
                return KPISnapshot.model_validate_json(data)
        except Exception:
            pass
        return None
