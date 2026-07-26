"""
API Gateway — Settings

All configuration for the API Gateway service loaded from environment variables.
Inherits common fields from shared BaseServiceSettings.
"""

from __future__ import annotations

from functools import lru_cache

from shared.config.base_settings import BaseServiceSettings


class GatewaySettings(BaseServiceSettings):
    """API Gateway configuration."""

    SERVICE_NAME: str = "gateway"
    PORT: int = 8000

    # Upstream service URLs
    SIMULATION_SERVICE_URL: str = "http://simulation-service:8001"
    AGENT_SERVICE_URL: str = "http://agent-service:8002"
    ANALYTICS_SERVICE_URL: str = "http://analytics-service:8003"

    # HTTP client configuration
    HTTP_TIMEOUT_SECONDS: float = 30.0
    HTTP_MAX_CONNECTIONS: int = 100
    HTTP_MAX_KEEPALIVE: int = 20

    # Rate limiting (stub — activate in Phase 3)
    RATE_LIMIT_ENABLED: bool = False
    RATE_LIMIT_REQUESTS_PER_MINUTE: int = 100

    # Auth (stub — activate in future)
    AUTH_ENABLED: bool = False
    JWT_SECRET_KEY: str = "not-set"
    JWT_ALGORITHM: str = "HS256"


@lru_cache(maxsize=1)
def get_settings() -> GatewaySettings:
    """Cached settings singleton — call this instead of instantiating directly."""
    return GatewaySettings()
