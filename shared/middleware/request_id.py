"""
Request ID & Correlation ID Middleware

Extracts or generates X-Request-ID and X-Correlation-ID headers for every incoming request,
injects them into response headers, and binds them to the structlog context.
"""

from __future__ import annotations

import uuid
from typing import Callable

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware

from shared.logging.context import bind_log_context, clear_log_context


class RequestIDMiddleware(BaseHTTPMiddleware):
    """Middleware for request and correlation tracing across microservices."""

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        clear_log_context()

        request_id = request.headers.get("X-Request-ID") or str(uuid.uuid4())
        correlation_id = request.headers.get("X-Correlation-ID") or request_id
        simulation_id = request.headers.get("X-Simulation-ID")

        bind_log_context(
            request_id=request_id,
            correlation_id=correlation_id,
            simulation_id=simulation_id,
        )

        request.state.request_id = request_id
        request.state.correlation_id = correlation_id
        if simulation_id:
            request.state.simulation_id = simulation_id

        response: Response = await call_next(request)

        response.headers["X-Request-ID"] = request_id
        response.headers["X-Correlation-ID"] = correlation_id
        if simulation_id:
            response.headers["X-Simulation-ID"] = simulation_id

        return response
