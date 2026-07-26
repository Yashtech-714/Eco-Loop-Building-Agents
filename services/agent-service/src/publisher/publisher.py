"""
Agent Redis Event Publisher

Publishes Agent Service decision events to Redis Streams topics:
- agent.decision.created
- agent.decision.validated
- agent.decision.completed
- agent.reflection.completed
"""

from __future__ import annotations

import uuid
from typing import Optional

from shared.contracts.agent import AgentDecision
from shared.contracts.control import ControlAction
from shared.events.schemas import AgentDecisionCompletedEvent
from shared.events.topics import STREAM_AGENT_DECISION_COMPLETED
from shared.logging import get_logger
from shared.redis.connection import RedisConnectionManager
from shared.redis.publisher import BaseRedisPublisher

logger = get_logger("agent.publisher")


class AgentPublisher:
    """Event publisher for Agent Service decision and reflection events."""

    def __init__(self, connection_manager: RedisConnectionManager) -> None:
        self._publisher = BaseRedisPublisher[AgentDecisionCompletedEvent](
            connection_manager=connection_manager,
            service_name="agent-service",
        )

    async def publish_decision_completed(
        self, decision: AgentDecision, action: ControlAction
    ) -> Optional[str]:
        """Publish agent.decision.completed event."""
        # Use model_validate with dicts to avoid Pydantic v2 nested-model type errors
        payload = AgentDecisionCompletedEvent.model_validate({
            "decision_id": decision.decision_id,
            "timestep": decision.timestep,
            "validated_action": action.model_dump(mode="json"),
            "explanation": decision.explanation,
            "confidence_score": decision.confidence_score,
            "inference_latency_ms": decision.inference_latency_ms,
            "total_step_latency_ms": decision.total_step_latency_ms,
            "full_decision": decision.model_dump(mode="json"),
        })
        try:
            msg_id = await self._publisher.publish_payload(
                topic=STREAM_AGENT_DECISION_COMPLETED,
                simulation_id=decision.simulation_id,
                data=payload,
                sequence=decision.timestep,
            )
            return msg_id
        except Exception as exc:
            logger.error(
                "failed_to_publish_agent_decision_completed",
                decision_id=str(decision.decision_id),
                error=str(exc),
            )
            return None
