"""
Structlog Context Variables Helper

Utilities for binding and clearing context variables (request_id, correlation_id, simulation_id)
across async execution contexts.
"""

from __future__ import annotations

from typing import Optional

import structlog


def bind_log_context(
    *,
    request_id: Optional[str] = None,
    correlation_id: Optional[str] = None,
    simulation_id: Optional[str] = None,
    **kwargs: str,
) -> None:
    """Bind contextual attributes to all subsequent log records in the current async context."""
    ctx: dict[str, str] = {}
    if request_id:
        ctx["request_id"] = request_id
    if correlation_id:
        ctx["correlation_id"] = correlation_id
    if simulation_id:
        ctx["simulation_id"] = simulation_id
    ctx.update(kwargs)
    structlog.contextvars.bind_contextvars(**ctx)


def clear_log_context() -> None:
    """Clear all bound context variables for the current async context."""
    structlog.contextvars.clear_contextvars()
