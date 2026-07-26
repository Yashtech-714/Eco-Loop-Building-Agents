"""
Agent Redis Event Consumer

Subscribes to Redis Streams topic `sim.metrics.timestep`, deserializes BuildingMetrics
from RawEnvelope.raw_data JSON, and triggers AgentOrchestrator execution.
"""

from __future__ import annotations

import json
from typing import TYPE_CHECKING

from shared.contracts.metrics import BuildingMetrics
from shared.events.topics import STREAM_SIM_METRICS_TIMESTEP
from shared.logging import get_logger
from shared.redis.connection import RedisConnectionManager
from shared.redis.consumer import BaseRedisConsumer, RawEnvelope

if TYPE_CHECKING:
    from src.orchestrator.orchestrator import AgentOrchestrator

logger = get_logger("agent.consumer")


class AgentConsumer:
    """Subscriber for sim.metrics.timestep events."""

    def __init__(
        self,
        connection_manager: RedisConnectionManager,
        orchestrator: AgentOrchestrator,
    ) -> None:
        self.orchestrator = orchestrator
        self._consumer = BaseRedisConsumer[BuildingMetrics](
            connection_manager=connection_manager,
            stream_name=STREAM_SIM_METRICS_TIMESTEP,
            consumer_name="agent-service-consumer",
        )
        self._consumer.register_handler(self._handle_timestep_event)

    async def start(self) -> None:
        """Start consumer background listener task."""
        await self._consumer.start_listening()
        logger.info("agent_consumer_started", topic=STREAM_SIM_METRICS_TIMESTEP)

    async def stop(self) -> None:
        """Stop consumer listener task."""
        await self._consumer.stop_listening()
        logger.info("agent_consumer_stopped")

    async def _handle_timestep_event(self, envelope: RawEnvelope) -> None:
        """
        Parse BuildingMetrics from raw envelope JSON and run cognitive cycle.
        The raw_data field contains the full EventEnvelope JSON; extract inner 'data'.
        """
        try:
            outer = json.loads(envelope.raw_data)
            inner = outer.get("data", outer)
            if isinstance(inner, str):
                metrics = BuildingMetrics.model_validate_json(inner)
            else:
                metrics = BuildingMetrics.model_validate(inner)

            logger.debug(
                "agent_consumer_received_metrics",
                simulation_id=str(metrics.simulation_id),
                timestep=metrics.timestep,
                power_kw=round(metrics.total_power_w / 1000, 2),
            )
            await self.orchestrator.process_timestep_telemetry(metrics)
        except Exception as exc:
            logger.error("agent_consumer_handler_failed", error=str(exc))
