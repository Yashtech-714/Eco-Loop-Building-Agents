"""Analytics Service settings."""

from __future__ import annotations

from functools import lru_cache

from shared.config.base_settings import BaseServiceSettings


class AnalyticsSettings(BaseServiceSettings):
    """Analytics Service configuration."""

    SERVICE_NAME: str = "analytics-service"
    PORT: int = 8003

    # Analytics database
    ANALYTICS_DB_URL: str = "postgresql+asyncpg://eco_analytics:password@postgres-analytics:5432/eco_analytics"
    ANALYTICS_DB_POOL_SIZE: int = 15
    ANALYTICS_DB_MAX_OVERFLOW: int = 30

    # Carbon intensity
    CARBON_INTENSITY_KG_PER_KWH: float = 0.82  # India grid average

    # WebSocket broadcast interval
    WS_BROADCAST_INTERVAL_SECONDS: float = 2.0

    # Time-series data retention
    TIMESERIES_RETENTION_DAYS: int = 90
    DASHBOARD_CHART_WINDOW_MINUTES: int = 60


@lru_cache(maxsize=1)
def get_settings() -> AnalyticsSettings:
    return AnalyticsSettings()
