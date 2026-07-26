"""
Timing & Duration Logging Middleware

Measures API request execution duration, attaches Server-Timing response headers,
and logs structured timing info.
"""

from __future__ import annotations

import time
from typing import Callable

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware

from shared.logging import get_logger

logger = get_logger("middleware.timing")


class TimingMiddleware(BaseHTTPMiddleware):
    """Measures request execution latency and adds Server-Timing header."""

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        start_time = time.perf_counter()
        
        response: Response = await call_next(request)
        
        duration_ms = (time.perf_counter() - start_time) * 1000.0
        response.headers["Server-Timing"] = f"app;dur={duration_ms:.2f}"
        request.state.execution_time_ms = duration_ms

        logger.info(
            "request_processed",
            method=request.method,
            path=request.url.path,
            status_code=response.status_code,
            duration_ms=round(duration_ms, 2),
        )

        return response
