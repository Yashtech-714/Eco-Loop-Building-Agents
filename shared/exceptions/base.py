"""
Platform Exception Hierarchy

All custom exceptions for the Eco-Loop Platform.
Services should raise these (or subclasses) rather than generic exceptions.
The API layer maps these to appropriate HTTP status codes and standard ErrorResponse envelopes.
"""

from __future__ import annotations

from typing import Any, Optional


class BasePlatformException(Exception):
    """
    Base class for all Eco-Loop Platform exceptions.
    All custom exceptions must inherit from this.
    """

    error_code: str = "ECO_LOOP_ERROR"
    http_status_code: int = 500
    message: str = "An unexpected platform error occurred."

    def __init__(
        self,
        message: Optional[str] = None,
        details: Optional[Any] = None,
        error_code: Optional[str] = None,
    ) -> None:
        self.message = message or self.__class__.message
        self.details = details
        if error_code:
            self.error_code = error_code
        super().__init__(self.message)

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(code={self.error_code}, message={self.message!r})"


# Alias for backward compatibility
EcoLoopBaseException = BasePlatformException


# ---------------------------------------------------------------------------
# Infrastructure Exceptions
# ---------------------------------------------------------------------------


class ConfigurationException(BasePlatformException):
    """Raised when configuration loading or validation fails."""

    error_code = "CONFIGURATION_ERROR"
    http_status_code = 500
    message = "Platform configuration loading or validation failed."


class ValidationException(BasePlatformException):
    """Raised when request or domain validation fails."""

    error_code = "VALIDATION_ERROR"
    http_status_code = 422
    message = "Validation check failed."


class ServiceUnavailableException(BasePlatformException):
    """Raised when a downstream service is unreachable."""

    error_code = "SERVICE_UNAVAILABLE"
    http_status_code = 503
    message = "A required service is currently unavailable."


class CircuitOpenError(ServiceUnavailableException):
    """Raised when the circuit breaker is open for a downstream service."""

    error_code = "CIRCUIT_OPEN"
    message = "Circuit breaker is open. Request rejected to protect downstream service."


class DatabaseException(BasePlatformException):
    """Raised when a database query or transaction fails."""

    error_code = "DATABASE_ERROR"
    http_status_code = 500
    message = "Database operation failed."


class RedisException(BasePlatformException):
    """Raised when a Redis event pub/sub or cache operation fails."""

    error_code = "REDIS_ERROR"
    http_status_code = 500
    message = "Redis operation failed."


class ExternalAPIException(BasePlatformException):
    """Raised when an external HTTP call fails."""

    error_code = "EXTERNAL_API_ERROR"
    http_status_code = 502
    message = "External API call failed."


class HealthCheckException(BasePlatformException):
    """Raised when a critical health check fails."""

    error_code = "HEALTH_CHECK_FAILED"
    http_status_code = 503
    message = "Health check verification failed."


# ---------------------------------------------------------------------------
# Service Domain Exceptions
# ---------------------------------------------------------------------------


class GatewayException(BasePlatformException):
    """Raised by API Gateway for routing or proxy failures."""

    error_code = "GATEWAY_ERROR"
    http_status_code = 502
    message = "API Gateway request routing failed."


class SimulationException(BasePlatformException):
    """Raised during simulation lifecycle or execution failures."""

    error_code = "SIMULATION_ERROR"
    http_status_code = 500
    message = "Simulation operation failed."


class AgentException(BasePlatformException):
    """Raised during AI agent reasoning or execution failures."""

    error_code = "AGENT_ERROR"
    http_status_code = 500
    message = "Agent execution failed."


class AnalyticsException(BasePlatformException):
    """Raised during analytics, KPI, or report computation failures."""

    error_code = "ANALYTICS_ERROR"
    http_status_code = 500
    message = "Analytics computation failed."


# ---------------------------------------------------------------------------
# Specific Domain Exception Subclasses
# ---------------------------------------------------------------------------


class SimulationNotFoundError(SimulationException):
    """Raised when a simulation run ID does not exist."""

    error_code = "SIMULATION_NOT_FOUND"
    http_status_code = 404
    message = "Simulation run not found."


class SimulationNotRunningError(SimulationException):
    """Raised when an operation requires a running simulation but none is active."""

    error_code = "SIMULATION_NOT_RUNNING"
    http_status_code = 409
    message = "No simulation is currently running."


class SimulationAlreadyRunningError(SimulationException):
    """Raised when attempting to start a simulation when one is already active."""

    error_code = "SIMULATION_ALREADY_RUNNING"
    http_status_code = 409
    message = "A simulation is already running."


class EnergyPlusError(SimulationException):
    """Raised when EnergyPlus encounters an error during simulation."""

    error_code = "ENERGYPLUS_ERROR"
    http_status_code = 500
    message = "EnergyPlus simulation engine error."


class LLMInferenceError(AgentException):
    """Raised when the LLM fails to produce a response."""

    error_code = "LLM_INFERENCE_ERROR"
    http_status_code = 502
    message = "LLM inference failed."


class LLMParseError(AgentException):
    """Raised when the LLM response cannot be parsed into a valid AgentDecision."""

    error_code = "LLM_PARSE_ERROR"
    http_status_code = 502
    message = "Failed to parse LLM response as a valid decision."


class ConstraintViolationError(AgentException):
    """Raised when a proposed control action violates hard constraints."""

    error_code = "CONSTRAINT_VIOLATION"
    http_status_code = 422
    message = "Control action violates HVAC or comfort constraints."


class NotFoundError(BasePlatformException):
    """Generic not found error."""

    error_code = "NOT_FOUND"
    http_status_code = 404
    message = "The requested resource was not found."


class UnauthorizedError(BasePlatformException):
    """Raised when authentication is required but not provided."""

    error_code = "UNAUTHORIZED"
    http_status_code = 401
    message = "Authentication required."
