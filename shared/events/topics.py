"""
Redis Stream Topic Constants

Single source of truth for all Redis Stream names (topics).
Import these constants everywhere — never hardcode stream names.

Kafka Migration Note:
    Replacing Redis Streams with Kafka requires only changing the
    client implementation. Stream names map 1:1 to Kafka topic names.
    No business code changes required.
"""

# ---------------------------------------------------------------------------
# Stream Names
# ---------------------------------------------------------------------------

STREAM_SIM_METRICS_TIMESTEP = "sim.metrics.timestep"
"""
Published by: Simulation Service
Consumed by:  Agent Service, Analytics Service

Payload: MetricsTimestepEvent
Trigger: Every EnergyPlus timestep callback
"""

STREAM_AGENT_DECISION_COMPLETED = "agent.decision.completed"
"""
Published by: Agent Service
Consumed by:  Analytics Service

Payload: AgentDecisionCompletedEvent
Trigger: After agent completes a full decision cycle
"""

STREAM_SIM_SETPOINTS_APPLIED = "sim.setpoints.applied"
"""
Published by: Simulation Service
Consumed by:  Analytics Service

Payload: SetpointsAppliedEvent
Trigger: After EnergyPlus confirms setpoint actuation
"""

STREAM_ANALYTICS_KPI_UPDATED = "analytics.kpi.updated"
"""
Published by: Analytics Service
Consumed by:  Dashboard (via WebSocket push — not direct Redis consumption)

Payload: AnalyticsKPIUpdatedEvent
Trigger: After KPIs are recalculated for a timestep
"""

# ---------------------------------------------------------------------------
# Consumer Configuration
# ---------------------------------------------------------------------------

CONSUMER_GROUP = "eco-loop-consumers"
"""Default Redis Streams consumer group name."""

ALL_STREAMS = [
    STREAM_SIM_METRICS_TIMESTEP,
    STREAM_AGENT_DECISION_COMPLETED,
    STREAM_SIM_SETPOINTS_APPLIED,
    STREAM_ANALYTICS_KPI_UPDATED,
]
"""All stream names — useful for initializing consumer groups."""
