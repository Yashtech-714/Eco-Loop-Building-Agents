"""
Circuit Breaker Pattern Implementation

Implements stateful circuit breaker (CLOSED -> OPEN -> HALF_OPEN) to prevent cascade failures
when communicating with downstream microservices.
"""

from __future__ import annotations

import asyncio
import time
from enum import Enum
from typing import Optional

from shared.exceptions import CircuitOpenError
from shared.logging import get_logger

logger = get_logger("http.circuit_breaker")


class CircuitState(str, Enum):
    """Circuit breaker states."""

    CLOSED = "CLOSED"        # Normal operation: requests pass through
    OPEN = "OPEN"            # Failure threshold breached: requests fail fast
    HALF_OPEN = "HALF_OPEN"  # Recovery testing: limited requests allowed


class CircuitBreaker:
    """
    Stateful circuit breaker protector.

    Args:
        name: Name of the circuit (e.g. "simulation-service").
        failure_threshold: Consecutive failures to trip circuit OPEN.
        recovery_time_seconds: Seconds to wait before transitioning OPEN -> HALF_OPEN.
    """

    def __init__(
        self,
        name: str,
        failure_threshold: int = 3,
        recovery_time_seconds: float = 30.0,
    ) -> None:
        self.name = name
        self.failure_threshold = failure_threshold
        self.recovery_time_seconds = recovery_time_seconds

        self.state = CircuitState.CLOSED
        self.failure_count = 0
        self.last_state_change = time.monotonic()
        self._lock = asyncio.Lock()

    async def allow_request(self) -> bool:
        """Check if a request is allowed to proceed."""
        async with self._lock:
            now = time.monotonic()

            if self.state == CircuitState.CLOSED:
                return True

            if self.state == CircuitState.OPEN:
                if now - self.last_state_change >= self.recovery_time_seconds:
                    self.state = CircuitState.HALF_OPEN
                    self.last_state_change = now
                    logger.info("circuit_breaker_half_open", name=self.name)
                    return True
                else:
                    return False

            if self.state == CircuitState.HALF_OPEN:
                return True

            return False

    async def record_success(self) -> None:
        """Record successful call and reset failure counter."""
        async with self._lock:
            if self.state != CircuitState.CLOSED:
                logger.info("circuit_breaker_closed", name=self.name)
            self.failure_count = 0
            self.state = CircuitState.CLOSED
            self.last_state_change = time.monotonic()

    async def record_failure(self) -> None:
        """Record failed call and open circuit if threshold exceeded."""
        async with self._lock:
            self.failure_count += 1
            logger.warning(
                "circuit_breaker_failure",
                name=self.name,
                count=self.failure_count,
                threshold=self.failure_threshold,
            )

            if self.failure_count >= self.failure_threshold and self.state != CircuitState.OPEN:
                self.state = CircuitState.OPEN
                self.last_state_change = time.monotonic()
                logger.error("circuit_breaker_opened", name=self.name)

    async def execute(self, func: Callable, *args: Any, **kwargs: Any) -> Any:
        """Execute async function wrapped by circuit breaker."""
        if not await self.allow_request():
            raise CircuitOpenError(
                message=f"Circuit '{self.name}' is OPEN. Requests blocked to protect downstream service."
            )

        try:
            result = await func(*args, **kwargs)
            await self.record_success()
            return result
        except Exception as exc:
            await self.record_failure()
            raise
