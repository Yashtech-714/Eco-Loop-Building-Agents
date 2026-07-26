"""
Simulation Redis Event Publisher

Publishes typed CloudEvents envelopes for Simulation Service streams and lifecycle events:
- sim.metrics.timestep
- sim.setpoints.applied
- simulation.started
- simulation.completed
- simulation.failed
"""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import Dict, Optional

from shared.contracts.control import ControlAction
from shared.contracts.metrics import BuildingMetrics
from shared.events.schemas import SetpointsAppliedEvent
from shared.events.topics import STREAM_SIM_METRICS_TIMESTEP, STREAM_SIM_SETPOINTS_APPLIED
from shared.logging import get_logger
from shared.redis.connection import RedisConnectionManager
from shared.redis.publisher import BaseRedisPublisher

logger = get_logger("simulation.publisher")


class SimulationPublisher:
    """Event publisher for Simulation Service lifecycle and telemetry events."""

    def __init__(self, connection_manager: RedisConnectionManager) -> None:
        self._publisher = BaseRedisPublisher[BuildingMetrics](
            connection_manager=connection_manager,
            service_name="simulation-service",
        )
        self._action_publisher = BaseRedisPublisher[SetpointsAppliedEvent](
            connection_manager=connection_manager,
            service_name="simulation-service",
        )

    async def publish_metrics_timestep(self, metrics: BuildingMetrics) -> Optional[str]:
        """Publish sim.metrics.timestep event."""
        try:
            msg_id = await self._publisher.publish_payload(
                topic=STREAM_SIM_METRICS_TIMESTEP,
                simulation_id=metrics.simulation_id,
                data=metrics,
                sequence=metrics.timestep,
            )
            return msg_id
        except Exception as exc:
            logger.error(
                "failed_to_publish_metrics_timestep",
                simulation_id=str(metrics.simulation_id),
                timestep=metrics.timestep,
                error=str(exc),
            )
            return None

    async def publish_setpoints_applied(
        self,
        action: ControlAction,
        applied_setpoints: Dict[str, float],
    ) -> Optional[str]:
        """Publish sim.setpoints.applied event."""
        payload = SetpointsAppliedEvent(
            action_id=action.action_id,
            timestep=action.timestep,
            applied_zone_setpoints=applied_setpoints,
            acknowledged_at=datetime.utcnow(),
        )
        try:
            msg_id = await self._action_publisher.publish_payload(
                topic=STREAM_SIM_SETPOINTS_APPLIED,
                simulation_id=action.simulation_id,
                data=payload,
                sequence=action.timestep,
            )
            return msg_id
        except Exception as exc:
            logger.error(
                "failed_to_publish_setpoints_applied",
                action_id=str(action.action_id),
                error=str(exc),
            )
            return None
