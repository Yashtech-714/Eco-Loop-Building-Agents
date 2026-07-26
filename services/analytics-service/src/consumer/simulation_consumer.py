"""
Simulation Analytics Redis Consumer

Subscribes to Redis Stream `sim.metrics.timestep`, deserializes BuildingMetrics
from the RawEnvelope.raw_data JSON string, and triggers AnalyticsOrchestrator.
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
    from src.orchestrator.orchestrator import AnalyticsOrchestrator

logger = get_logger("analytics.simulation_consumer")


class SimulationAnalyticsConsumer:
    """Consumer listening to Simulation Service telemetry events."""

    def __init__(
        self,
        connection_manager: RedisConnectionManager,
        orchestrator: AnalyticsOrchestrator,
    ) -> None:
        self.orchestrator = orchestrator
        self._consumer = BaseRedisConsumer[BuildingMetrics](
            connection_manager=connection_manager,
            stream_name=STREAM_SIM_METRICS_TIMESTEP,
            consumer_name="analytics-service-sim-consumer",
        )
        self._consumer.register_handler(self._handle_raw_message)

    async def start(self) -> None:
        """Start listening to sim.metrics.timestep stream."""
        await self._consumer.start_listening()
        logger.info("analytics_sim_consumer_started", topic=STREAM_SIM_METRICS_TIMESTEP)

    async def stop(self) -> None:
        """Stop consumer listener task."""
        await self._consumer.stop_listening()

    async def _handle_raw_message(self, envelope: RawEnvelope) -> None:
        """
        Parse BuildingMetrics from raw envelope JSON and process through analytics.
        The raw_data field contains the full EventEnvelope JSON; extract inner 'data'.
        """
        try:
            outer = json.loads(envelope.raw_data)
            # The envelope 'data' field is the BuildingMetrics JSON object
            inner = outer.get("data", outer)
            if isinstance(inner, str):
                metrics = BuildingMetrics.model_validate_json(inner)
            else:
                metrics = BuildingMetrics.model_validate(inner)

            await self.orchestrator.process_metrics_telemetry(metrics)
            logger.debug(
                "analytics_sim_event_processed",
                timestep=metrics.timestep,
                power_kw=round(metrics.total_power_w / 1000, 2),
            )
        except Exception as exc:
            logger.error("analytics_sim_consumer_failed", error=str(exc))
