"""
Health System Models

Data models representing component and system health status.
"""

from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Any, Optional

from pydantic import BaseModel, Field


class HealthState(str, Enum):
    """Component or system health state."""

    HEALTHY = "healthy"
    DEGRADED = "degraded"
    UNHEALTHY = "unhealthy"


class ComponentStatus(BaseModel):
    """Health status of an individual component or dependency (e.g. Redis, DB, Ollama)."""

    name: str = Field(..., description="Dependency or component name")
    status: HealthState = Field(HealthState.HEALTHY)
    details: Optional[dict[str, Any]] = Field(None, description="Optional diagnostic details")
    latency_ms: Optional[float] = Field(None, description="Response time in milliseconds")
    error: Optional[str] = Field(None, description="Error message if unhealthy")


class HealthCheckReport(BaseModel):
    """Complete aggregated health check report for a microservice."""

    status: HealthState = Field(HealthState.HEALTHY)
    service: str = Field(..., description="Service identifier")
    version: str = Field("0.1.0")
    environment: str = Field("development")
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    components: list[ComponentStatus] = Field(default_factory=list)
