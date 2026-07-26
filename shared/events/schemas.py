"""
Event Payload Schemas

Typed Pydantic models for the `data` field of each event type.
Each class represents the payload of one Redis Stream message.
"""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field

from contracts.analytics import DashboardRecord, KPISnapshot
from contracts.agent import AgentDecision
from contracts.control import ControlAction
from contracts.metrics import BuildingMetrics


class MetricsTimestepEvent(BaseModel):
    """
    Payload for stream: sim.metrics.timestep
    Published by: Simulation Service — every EnergyPlus timestep
    Consumed by:  Agent Service, Analytics Service
    """

    timestep: int = Field(..., ge=0)
    sim_time: datetime
    metrics: BuildingMetrics


class AgentDecisionCompletedEvent(BaseModel):
    """
    Payload for stream: agent.decision.completed
    Published by: Agent Service — after each decision cycle
    Consumed by:  Analytics Service
    """

    decision_id: uuid.UUID
    timestep: int
    validated_action: ControlAction
    explanation: str
    confidence_score: float = Field(..., ge=0.0, le=1.0)
    inference_latency_ms: int = Field(..., ge=0)
    total_step_latency_ms: int = Field(..., ge=0)
    full_decision: Optional[AgentDecision] = Field(
        None, description="Full decision object for detailed storage"
    )


class SetpointsAppliedEvent(BaseModel):
    """
    Payload for stream: sim.setpoints.applied
    Published by: Simulation Service — after EnergyPlus confirms actuation
    Consumed by:  Analytics Service
    """

    action_id: uuid.UUID
    timestep: int
    applied_zone_setpoints: dict[str, float] = Field(
        default_factory=dict, description="Zone → confirmed setpoint (°C)"
    )
    acknowledged_at: datetime = Field(default_factory=datetime.utcnow)


class AnalyticsKPIUpdatedEvent(BaseModel):
    """
    Payload for stream: analytics.kpi.updated
    Published by: Analytics Service — after KPI recalculation
    Consumed by:  Dashboard (via WebSocket push)
    """

    timestep: int
    kpi_snapshot: KPISnapshot
    dashboard_record: DashboardRecord
