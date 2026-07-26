"""
Events Package

Redis Streams event schemas, topic constants, and the CloudEvents-compatible
event envelope for all inter-service asynchronous communication.

Usage:
    from events.topics import STREAM_SIM_METRICS_TIMESTEP
    from events.schemas import MetricsTimestepEvent
    from events.envelope import EventEnvelope
"""

from .envelope import EventEnvelope
from .schemas import (
    AnalyticsKPIUpdatedEvent,
    AgentDecisionCompletedEvent,
    MetricsTimestepEvent,
    SetpointsAppliedEvent,
)
from .topics import (
    STREAM_AGENT_DECISION_COMPLETED,
    STREAM_ANALYTICS_KPI_UPDATED,
    STREAM_SIM_METRICS_TIMESTEP,
    STREAM_SIM_SETPOINTS_APPLIED,
    ALL_STREAMS,
    CONSUMER_GROUP,
)

__all__ = [
    "EventEnvelope",
    "MetricsTimestepEvent",
    "AgentDecisionCompletedEvent",
    "SetpointsAppliedEvent",
    "AnalyticsKPIUpdatedEvent",
    "STREAM_SIM_METRICS_TIMESTEP",
    "STREAM_AGENT_DECISION_COMPLETED",
    "STREAM_SIM_SETPOINTS_APPLIED",
    "STREAM_ANALYTICS_KPI_UPDATED",
    "ALL_STREAMS",
    "CONSUMER_GROUP",
]
