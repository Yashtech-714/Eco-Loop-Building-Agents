"""
Health System Registry & Base Checker

Abstract health checker base class and HealthRegistry container for registering
and executing component health checks (Liveness, Readiness, Startup).
"""

from __future__ import annotations

import time
from typing import Sequence

from shared.health.models import ComponentStatus, HealthCheckReport, HealthState
from shared.interfaces.base import HealthCheck


class BaseHealthChecker(HealthCheck):
    """
    Base class for implementing component-specific health checks
    (e.g., RedisHealthChecker, DatabaseHealthChecker, OllamaHealthChecker).
    """

    @property
    def name(self) -> str:
        return self.__class__.__name__.replace("HealthChecker", "").lower()

    async def check_health(self) -> dict:
        """Executes perform_check and measures latency."""
        start_time = time.perf_counter()
        try:
            is_healthy, details = await self.perform_check()
            latency = (time.perf_counter() - start_time) * 1000.0
            return {
                "status": HealthState.HEALTHY if is_healthy else HealthState.UNHEALTHY,
                "latency_ms": round(latency, 2),
                "details": details,
                "error": None if is_healthy else "Check returned false",
            }
        except Exception as exc:
            latency = (time.perf_counter() - start_time) * 1000.0
            return {
                "status": HealthState.UNHEALTHY,
                "latency_ms": round(latency, 2),
                "details": None,
                "error": str(exc),
            }

    async def perform_check(self) -> tuple[bool, dict | None]:
        """Subclasses override this method to implement concrete ping logic."""
        return True, {"status": "ok"}


class HealthRegistry:
    """Registry managing and executing all registered component health checks for a service."""

    def __init__(self, service_name: str, version: str = "0.1.0", environment: str = "development") -> None:
        self.service_name = service_name
        self.version = version
        self.environment = environment
        self._checkers: dict[str, HealthCheck] = {}

    def register(self, checker: HealthCheck) -> None:
        """Register a health checker."""
        self._checkers[checker.name] = checker

    async def run_checks(self) -> HealthCheckReport:
        """Run all registered health checks concurrently and aggregate status."""
        components: list[ComponentStatus] = []
        overall_status = HealthState.HEALTHY

        for name, checker in self._checkers.items():
            result = await checker.check_health()
            comp_status = result["status"]

            if comp_status == HealthState.UNHEALTHY:
                overall_status = HealthState.UNHEALTHY
            elif comp_status == HealthState.DEGRADED and overall_status != HealthState.UNHEALTHY:
                overall_status = HealthState.DEGRADED

            components.append(
                ComponentStatus(
                    name=name,
                    status=comp_status,
                    latency_ms=result.get("latency_ms"),
                    details=result.get("details"),
                    error=result.get("error"),
                )
            )

        return HealthCheckReport(
            status=overall_status,
            service=self.service_name,
            version=self.version,
            environment=self.environment,
            components=components,
        )
