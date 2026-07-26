"""
Reusable FastAPI Application Factory & Bootstrap

Provides `create_app` factory for assembling FastAPI microservices with standard middleware,
exception handlers, health check routes, CORS policies, logging, and startup/shutdown lifecycles.
"""

from __future__ import annotations

from contextlib import asynccontextmanager
from typing import AsyncGenerator, Callable, Optional, Sequence

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware

from shared.config.base_settings import BaseServiceSettings
from shared.database.connection import DatabaseManager
from shared.exceptions.base import BasePlatformException
from shared.health.checker import HealthRegistry
from shared.health.models import HealthCheckReport, HealthState
from shared.logging.structured_logger import configure_logging, get_logger
from shared.middleware import (
    RequestIDMiddleware,
    SecurityHeadersMiddleware,
    TimingMiddleware,
    platform_exception_handler,
    unhandled_exception_handler,
    validation_exception_handler,
)
from shared.redis.connection import RedisConnectionManager


def create_app(
    settings: BaseServiceSettings,
    *,
    health_registry: Optional[HealthRegistry] = None,
    startup_handlers: Optional[Sequence[Callable[[], Any]]] = None,
    shutdown_handlers: Optional[Sequence[Callable[[], Any]]] = None,
    include_db: bool = False,
    include_redis: bool = False,
) -> FastAPI:
    """
    Factory function for bootstrapping microservice FastAPI instances.

    Args:
        settings: Service settings instance extending BaseServiceSettings.
        health_registry: Optional HealthRegistry for registration.
        startup_handlers: Custom startup lifecycle hooks.
        shutdown_handlers: Custom shutdown lifecycle hooks.
        include_db: Whether to initialize DatabaseManager on startup.
        include_redis: Whether to initialize RedisConnectionManager on startup.

    Returns:
        Configured FastAPI application instance.
    """
    # 1. Configure structured logging
    configure_logging(
        service_name=settings.SERVICE_NAME,
        level=settings.LOG_LEVEL,
        environment=settings.ENVIRONMENT,
        version=settings.SERVICE_VERSION,
        json_output=(settings.LOG_FORMAT == "json" or settings.ENVIRONMENT == "production"),
    )
    logger = get_logger(settings.SERVICE_NAME)

    # 2. Define lifespan context manager
    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
        logger.info("service_startup_initiating", service=settings.SERVICE_NAME)
        app.state.settings = settings

        # Initialize Redis manager if requested
        if include_redis:
            redis_mgr = RedisConnectionManager(
                url=settings.REDIS_URL,
                max_connections=settings.REDIS_MAX_CONNECTIONS,
            )
            try:
                await redis_mgr.initialize()
                app.state.redis_manager = redis_mgr
            except Exception as exc:
                logger.warning("redis_startup_failed_degraded", error=str(exc))

        # Initialize Database manager if requested
        if include_db:
            db_url = getattr(settings, f"{settings.SERVICE_NAME.upper().replace('-', '_')}_DB_URL", "sqlite+aiosqlite:///:memory:")
            db_mgr = DatabaseManager(db_url=db_url)
            try:
                await db_mgr.initialize()
                app.state.db_manager = db_mgr
            except Exception as exc:
                logger.warning("database_startup_failed_degraded", error=str(exc))

        # Run custom startup hooks
        if startup_handlers:
            for handler in startup_handlers:
                res = handler()
                if hasattr(res, "__await__"):
                    await res

        logger.info("service_startup_complete", service=settings.SERVICE_NAME, port=settings.PORT)
        yield

        # Shutdown sequence
        logger.info("service_shutdown_initiating", service=settings.SERVICE_NAME)

        if shutdown_handlers:
            for handler in shutdown_handlers:
                res = handler()
                if hasattr(res, "__await__"):
                    await res

        if hasattr(app.state, "redis_manager") and app.state.redis_manager:
            await app.state.redis_manager.close()

        if hasattr(app.state, "db_manager") and app.state.db_manager:
            await app.state.db_manager.close()

        logger.info("service_shutdown_complete", service=settings.SERVICE_NAME)

    # 3. Instantiate FastAPI app
    app = FastAPI(
        title=f"Eco-Loop — {settings.SERVICE_NAME.title()}",
        description=f"{settings.SERVICE_NAME.title()} microservice for Eco-Loop Building Optimization Platform.",
        version=settings.SERVICE_VERSION,
        docs_url="/docs",
        redoc_url="/redoc",
        lifespan=lifespan,
    )

    # 4. Register Middlewares (Order: Outer -> Inner)
    app.add_middleware(SecurityHeadersMiddleware)
    app.add_middleware(TimingMiddleware)
    app.add_middleware(RequestIDMiddleware)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # 5. Register Exception Handlers
    app.add_exception_handler(BasePlatformException, platform_exception_handler)
    app.add_exception_handler(RequestValidationError, validation_exception_handler)
    app.add_exception_handler(Exception, unhandled_exception_handler)

    # 6. Standard Health Routes
    registry = health_registry or HealthRegistry(
        service_name=settings.SERVICE_NAME,
        version=settings.SERVICE_VERSION,
        environment=settings.ENVIRONMENT,
    )

    @app.get("/health", tags=["health"], response_model=HealthCheckReport)
    async def health_check() -> HealthCheckReport:
        """Aggregated service health report."""
        return await registry.run_checks()

    @app.get("/health/liveness", tags=["health"])
    async def liveness() -> dict[str, str]:
        """K8s Liveness probe."""
        return {"status": "alive"}

    @app.get("/health/readiness", tags=["health"])
    async def readiness() -> dict[str, str]:
        """K8s Readiness probe."""
        report = await registry.run_checks()
        if report.status == HealthState.UNHEALTHY:
            from fastapi import Response
            return Response(status_code=530, content='{"status":"not_ready"}')
        return {"status": "ready"}

    return app
