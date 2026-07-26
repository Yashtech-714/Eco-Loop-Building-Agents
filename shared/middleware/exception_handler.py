"""
Global Exception Handling Middleware & Exception Handlers

Catches all unhandled exceptions and BasePlatformExceptions, converting them into
standard ErrorResponse JSON payloads with appropriate HTTP status codes.
"""

from __future__ import annotations

from fastapi import Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from shared.contracts.responses import (
    ErrorResponse,
    MetadataResponse,
    ValidationErrorItem,
    ValidationErrorResponse,
)
from shared.exceptions.base import BasePlatformException
from shared.logging import get_logger

logger = get_logger("middleware.exceptions")


async def platform_exception_handler(request: Request, exc: BasePlatformException) -> JSONResponse:
    """Handler for all custom platform exceptions (BasePlatformException)."""
    request_id = getattr(request.state, "request_id", None)
    exec_time = getattr(request.state, "execution_time_ms", None)

    logger.error(
        "platform_exception_caught",
        error_code=exc.error_code,
        status_code=exc.http_status_code,
        message=exc.message,
        details=exc.details,
    )

    response_payload = ErrorResponse(
        success=False,
        error_code=exc.error_code,
        message=exc.message,
        details=exc.details,
        metadata=MetadataResponse(
            request_id=request_id,
            execution_time_ms=exec_time,
        ),
    )

    return JSONResponse(
        status_code=exc.http_status_code,
        content=response_payload.model_dump(mode="json"),
    )


async def validation_exception_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    """Handler for FastAPI/Pydantic RequestValidationError (HTTP 422)."""
    request_id = getattr(request.state, "request_id", None)
    exec_time = getattr(request.state, "execution_time_ms", None)

    items: list[ValidationErrorItem] = []
    for error in exc.errors():
        field_path = " -> ".join(str(loc) for loc in error.get("loc", []))
        items.append(
            ValidationErrorItem(
                field=field_path,
                message=error.get("msg", "Invalid value"),
                invalid_value=error.get("input"),
            )
        )

    logger.warning(
        "request_validation_failed",
        error_count=len(items),
        path=request.url.path,
    )

    response_payload = ValidationErrorResponse(
        success=False,
        error_code="VALIDATION_ERROR",
        message="Request input validation failed.",
        errors=items,
        metadata=MetadataResponse(
            request_id=request_id,
            execution_time_ms=exec_time,
        ),
    )

    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content=response_payload.model_dump(mode="json"),
    )


async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Fallback handler for unexpected uncaught exceptions (HTTP 500)."""
    request_id = getattr(request.state, "request_id", None)
    exec_time = getattr(request.state, "execution_time_ms", None)

    logger.exception(
        "unhandled_exception_caught",
        error=str(exc),
        path=request.url.path,
    )

    response_payload = ErrorResponse(
        success=False,
        error_code="INTERNAL_SERVER_ERROR",
        message="An unexpected internal server error occurred.",
        details=str(exc) if request.app.debug else None,
        metadata=MetadataResponse(
            request_id=request_id,
            execution_time_ms=exec_time,
        ),
    )

    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=response_payload.model_dump(mode="json"),
    )
