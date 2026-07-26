"""
Shared Contracts Package

Pydantic v2 models that define the API and data contracts
shared across service boundaries.
"""

from .agent import AgentDecision, AgentStatus, ReasoningStep, ToolCall
from .analytics import CarbonMetrics, ComfortScore, DashboardRecord, KPISnapshot
from .control import ActuatorState, ControlAction, SetpointCommand
from .metrics import BuildingMetrics, WeatherData, ZoneMetrics
from .responses import (
    ErrorResponse,
    HealthResponse,
    MetadataResponse,
    PaginatedResponse,
    SuccessResponse,
    ValidationErrorItem,
    ValidationErrorResponse,
)
from .simulation import SimulationConfig, SimulationState, SimulationStatus, SimulationSummary

__all__ = [
    # Simulation
    "SimulationState",
    "SimulationConfig",
    "SimulationStatus",
    "SimulationSummary",
    # Metrics
    "BuildingMetrics",
    "ZoneMetrics",
    "WeatherData",
    # Agent
    "AgentDecision",
    "AgentStatus",
    "ReasoningStep",
    "ToolCall",
    # Control
    "ControlAction",
    "SetpointCommand",
    "ActuatorState",
    # Analytics
    "KPISnapshot",
    "ComfortScore",
    "CarbonMetrics",
    "DashboardRecord",
    # Responses
    "SuccessResponse",
    "ErrorResponse",
    "HealthResponse",
    "PaginatedResponse",
    "MetadataResponse",
    "ValidationErrorItem",
    "ValidationErrorResponse",
]
