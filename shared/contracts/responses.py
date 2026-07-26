"""
Standard API Response Models

Common response envelope models used by all services for consistent
REST API response shapes across the platform.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any, Generic, Optional, TypeVar

from pydantic import BaseModel, Field

T = TypeVar("T")


class MetadataResponse(BaseModel):
    """Metadata envelope section for platform API responses."""

    timestamp: datetime = Field(default_factory=datetime.utcnow)
    version: str = Field("0.1.0")
    request_id: Optional[str] = Field(None, description="Trace request ID")
    execution_time_ms: Optional[float] = Field(None, description="Execution duration in milliseconds")


class SuccessResponse(BaseModel, Generic[T]):
    """Standard success response envelope."""

    success: bool = Field(True)
    data: T
    message: Optional[str] = Field(None)
    metadata: MetadataResponse = Field(default_factory=MetadataResponse)


class ErrorResponse(BaseModel):
    """Standard error response envelope."""

    success: bool = Field(False)
    error_code: str = Field(..., description="Machine-readable error code")
    message: str = Field(..., description="Human-readable error message")
    details: Optional[Any] = Field(None, description="Additional error context")
    metadata: MetadataResponse = Field(default_factory=MetadataResponse)


class ValidationErrorItem(BaseModel):
    """Specific field-level validation error detail."""

    field: str = Field(..., description="Field path that failed validation")
    message: str = Field(..., description="Validation failure explanation")
    invalid_value: Optional[Any] = Field(None, description="The invalid input value")


class ValidationErrorResponse(BaseModel):
    """Structured response for HTTP 422 validation failures."""

    success: bool = Field(False)
    error_code: str = Field("VALIDATION_ERROR")
    message: str = Field("One or more validation constraints failed.")
    errors: list[ValidationErrorItem] = Field(default_factory=list)
    metadata: MetadataResponse = Field(default_factory=MetadataResponse)


class HealthResponse(BaseModel):
    """Standard health check response."""

    status: str = Field(..., description="'healthy' | 'degraded' | 'unhealthy'")
    service: str = Field(..., description="Service name")
    version: str = Field("0.1.0")
    dependencies: dict[str, str] = Field(
        default_factory=dict,
        description="Dependency name → status",
    )
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class PaginatedResponse(BaseModel, Generic[T]):
    """Standard paginated list response."""

    items: list[T]
    total: int = Field(..., ge=0, description="Total number of items")
    limit: int = Field(..., ge=1, description="Items per page")
    offset: int = Field(..., ge=0, description="Current page offset")
    has_more: bool = Field(False, description="Whether more items exist")
    metadata: MetadataResponse = Field(default_factory=MetadataResponse)
