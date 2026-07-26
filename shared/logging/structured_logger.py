"""
Structured Logger Factory

Provides a pre-configured structlog logger for all services.
Supports colored console logging for development and JSON formatting for production.
Automatically binds request_id, correlation_id, and simulation_id across async contexts.
"""

from __future__ import annotations

import logging
import sys
from typing import Optional

import structlog

from shared.interfaces.base import LoggerProvider


def configure_logging(
    service_name: str,
    level: str = "INFO",
    environment: str = "development",
    version: str = "0.1.0",
    json_output: bool = False,
) -> None:
    """
    Configure structlog for a service.

    Args:
        service_name: Service identifier bound to every log record.
        level:        Minimum log level (DEBUG, INFO, WARNING, ERROR, CRITICAL).
        environment:  Deployment environment (development, testing, production).
        version:      Service version string.
        json_output:  True for JSON output (production); False for colored console (development).
    """
    log_level = getattr(logging, level.upper(), logging.INFO)

    logging.basicConfig(
        format="%(message)s",
        stream=sys.stdout,
        level=log_level,
    )

    shared_processors: list = [
        structlog.contextvars.merge_contextvars,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso", utc=True),
        structlog.processors.StackInfoRenderer(),
    ]

    if json_output or environment == "production":
        shared_processors.append(structlog.processors.format_exc_info)
        renderer = structlog.processors.JSONRenderer()
    else:
        renderer = structlog.dev.ConsoleRenderer(colors=True)

    structlog.configure(
        processors=shared_processors + [renderer],
        wrapper_class=structlog.make_filtering_bound_logger(log_level),
        context_class=dict,
        logger_factory=structlog.stdlib.LoggerFactory(),
        cache_logger_on_first_use=True,
    )

    structlog.contextvars.bind_contextvars(
        service=service_name,
        environment=environment,
        version=version,
    )


def get_logger(
    service_name: str,
    *,
    simulation_id: Optional[str] = None,
    request_id: Optional[str] = None,
    correlation_id: Optional[str] = None,
) -> structlog.BoundLogger:
    """Get a bound logger instance with optional context attributes."""
    logger = structlog.get_logger(service_name)

    ctx = {}
    if simulation_id:
        ctx["simulation_id"] = simulation_id
    if request_id:
        ctx["request_id"] = request_id
    if correlation_id:
        ctx["correlation_id"] = correlation_id

    if ctx:
        logger = logger.bind(**ctx)

    return logger


class DefaultLoggerProvider(LoggerProvider):
    """Singleton implementation of LoggerProvider interface."""

    def __init__(self, default_service_name: str = "eco-loop") -> None:
        self._default_service_name = default_service_name

    def get_logger(self, name: str | None = None) -> structlog.BoundLogger:
        return get_logger(name or self._default_service_name)
