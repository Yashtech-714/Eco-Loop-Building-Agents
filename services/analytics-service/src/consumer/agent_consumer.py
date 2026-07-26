"""
Agent Analytics Redis Consumer

Subscribes to Redis Stream `agent.decision.completed` using shared BaseRedisConsumer.
Updates latest decision explanations for dashboard visualization.
"""

from __future__ import annotations

import json
from typing import TYPE_CHECKING

from shared.events.topics import STREAM_AGENT_DECISION_COMPLETED
from shared.logging import get_logger
from shared.redis.connection import RedisConnectionManager
from shared.redis.consumer import BaseRedisConsumer, RawEnvelope

if TYPE_CHECKING:
    from src.orchestrator.orchestrator import AnalyticsOrchestrator

logger = get_logger("analytics.agent_consumer")


class AgentAnalyticsConsumer:
    """Consumer listening to Agent Service decision events."""

    def __init__(
        self,
        connection_manager: RedisConnectionManager,
        orchestrator: AnalyticsOrchestrator,
    ) -> None:
        self.orchestrator = orchestrator
        self._consumer = BaseRedisConsumer(
            connection_manager=connection_manager,
            stream_name=STREAM_AGENT_DECISION_COMPLETED,
            consumer_name="analytics-service-agent-consumer",
        )
        self._consumer.register_handler(self._handle_agent_event)

    async def start(self) -> None:
        """Start listening to agent.decision.completed stream."""
        await self._consumer.start_listening()
        logger.info("analytics_agent_consumer_started", topic=STREAM_AGENT_DECISION_COMPLETED)

    async def stop(self) -> None:
        """Stop consumer listener task."""
        await self._consumer.stop_listening()

    async def _handle_agent_event(self, envelope: RawEnvelope) -> None:
        """Handle AgentDecisionCompletedEvent — extract explanation for dashboard."""
        try:
            outer = json.loads(envelope.raw_data)
            inner = outer.get("data", outer)
            if isinstance(inner, str):
                event_dict = json.loads(inner)
            else:
                event_dict = inner

            explanation = event_dict.get("explanation", "AI agent optimized setpoints.")
            self.orchestrator.latest_explanation = explanation
            logger.debug(
                "analytics_agent_decision_received",
                explanation=explanation[:80],
            )
        except Exception as exc:
            logger.error("analytics_agent_consumer_failed", error=str(exc))
