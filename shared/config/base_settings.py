"""
Shared Base Configuration

Pydantic BaseSettings that all services extend.
Provides common configuration fields and environment loading patterns.
"""

from __future__ import annotations

from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class BaseServiceSettings(BaseSettings):
    """
    Base settings class for all Eco-Loop Platform services.

    Each service creates its own Settings class that inherits from this.
    Service-specific fields are added in the subclass.

    Usage:
        class Settings(BaseServiceSettings):
            SERVICE_NAME: str = "my-service"
            MY_CUSTOM_FIELD: str = "value"

        settings = Settings()
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",  # Ignore unknown env vars
    )

    # ---------------------------------------------------------------------------
    # Service Identity
    # ---------------------------------------------------------------------------
    SERVICE_NAME: str = Field("eco-loop-service", description="Service identifier for logging/metrics")
    SERVICE_VERSION: str = Field("0.1.0", description="Semantic version string")
    ENVIRONMENT: Literal["development", "testing", "production"] = Field(
        "development", description="Deployment environment"
    )

    # ---------------------------------------------------------------------------
    # Logging
    # ---------------------------------------------------------------------------
    LOG_LEVEL: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = Field(
        "INFO", description="Minimum log level"
    )
    LOG_FORMAT: Literal["json", "console"] = Field(
        "json", description="Log output format (json for prod, console for dev)"
    )

    # ---------------------------------------------------------------------------
    # Redis (Event Bus + Cache)
    # ---------------------------------------------------------------------------
    REDIS_URL: str = Field("redis://localhost:6379/0", description="Redis connection URL")
    REDIS_MAX_CONNECTIONS: int = Field(20, ge=1)
    REDIS_STREAM_MAX_LEN: int = Field(10_000, ge=100, description="Max events per Redis stream")
    REDIS_CONSUMER_GROUP: str = Field("eco-loop-consumers")
    REDIS_CONSUMER_BLOCK_MS: int = Field(1_000, ge=100, description="Consumer blocking timeout (ms)")

    # ---------------------------------------------------------------------------
    # Server
    # ---------------------------------------------------------------------------
    HOST: str = Field("0.0.0.0")
    PORT: int = Field(8000, ge=1024, le=65535)
    WORKERS: int = Field(1, ge=1, description="Number of uvicorn worker processes")
    RELOAD: bool = Field(False, description="Enable auto-reload (development only)")

    # ---------------------------------------------------------------------------
    # CORS (Gateway-level, but referenced by all services)
    # ---------------------------------------------------------------------------
    CORS_ORIGINS: list[str] = Field(
        default_factory=lambda: ["http://localhost:3000", "http://localhost:8080"],
        description="Allowed CORS origins",
    )
