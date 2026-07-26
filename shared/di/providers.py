"""
FastAPI Dependency Injection Providers

Provides request-scoped and singleton dependency providers for settings, logging,
Redis manager, Database manager, and HTTP client instances.
"""

from __future__ import annotations

from typing import AsyncGenerator, Callable, Optional

from fastapi import Request

from shared.config.base_settings import BaseServiceSettings
from shared.database.connection import DatabaseManager
from shared.http.client import ResilientHttpClient
from shared.logging.structured_logger import get_logger
from shared.redis.connection import RedisConnectionManager


def get_settings_provider(settings_cls: type[BaseServiceSettings]) -> Callable[[], BaseServiceSettings]:
    """Factory returning singleton settings dependency for FastAPI Depends()."""
    instance: Optional[BaseServiceSettings] = None

    def _get_settings() -> BaseServiceSettings:
        nonlocal instance
        if instance is None:
            instance = settings_cls()
        return instance

    return _get_settings


async def get_redis_manager(request: Request) -> RedisConnectionManager:
    """Dependency retrieving application-wide Redis connection manager."""
    return request.app.state.redis_manager


async def get_db_manager(request: Request) -> DatabaseManager:
    """Dependency retrieving application-wide Database manager."""
    return request.app.state.db_manager


def get_logger_provider(service_name: str) -> Callable[[Request], Any]:
    """Dependency retrieving structlog logger bound to current request context."""
    def _get_logger(request: Request) -> Any:
        req_id = getattr(request.state, "request_id", None)
        sim_id = getattr(request.state, "simulation_id", None)
        return get_logger(service_name, request_id=req_id, simulation_id=sim_id)

    return _get_logger


def get_http_client_provider(target_service: str, target_url_setting_name: str) -> Callable[[Request], ResilientHttpClient]:
    """Dependency returning resilient HTTP client for target downstream service."""
    def _get_http_client(request: Request) -> ResilientHttpClient:
        settings = request.app.state.settings
        base_url = getattr(settings, target_url_setting_name, "http://localhost")
        return ResilientHttpClient(base_url=base_url, service_name=target_service)

    return _get_http_client
