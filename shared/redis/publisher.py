"""
Base Redis Event Publisher

Abstract base class and concrete Redis Streams event publisher using EventEnvelope.
"""

from __future__ import annotations

import uuid
from typing import Generic, TypeVar

from pydantic import BaseModel

from shared.events.envelope import EventEnvelope
from shared.exceptions import RedisException
from shared.interfaces.base import Publisher
from shared.logging import get_logger
from shared.redis.connection import RedisConnectionManager

logger = get_logger("redis.publisher")

T = TypeVar("T", bound=BaseModel)


class BaseRedisPublisher(Publisher[T], Generic[T]):
    """
    Base generic event publisher for publishing CloudEvents-compatible envelopes
    to Redis Streams topics.
    """

    def __init__(
        self,
        connection_manager: RedisConnectionManager,
        service_name: str,
        max_stream_len: int = 10000,
    ) -> None:
        self._connection_manager = connection_manager
        self._service_name = service_name
        self._max_stream_len = max_stream_len

    async def publish_payload(self, topic: str, simulation_id: uuid.UUID, data: T, sequence: int | None = None) -> str:
        """Wrap payload in EventEnvelope and publish to Redis Stream."""
        envelope = EventEnvelope[T](
            source=self._service_name,
            type=topic,
            simulation_id=simulation_id,
            sequence=sequence,
            data=data,
        )
        return await self.publish(topic, envelope)

    async def publish(self, topic: str, envelope: EventEnvelope[T]) -> str:
        """Publish CloudEvents envelope to Redis Stream via XADD."""
        try:
            client = await self._connection_manager.get_client()
            message_dict = envelope.to_redis_dict()

            msg_id = await client.xadd(
                name=topic,
                fields=message_dict,
                maxlen=self._max_stream_len,
                approximate=True,
            )

            logger.debug(
                "event_published",
                topic=topic,
                msg_id=msg_id,
                event_id=str(envelope.id),
                simulation_id=str(envelope.simulation_id),
            )
            return str(msg_id)

        except Exception as exc:
            logger.error("event_publish_failed", topic=topic, error=str(exc))
            raise RedisException(f"Failed to publish event to stream '{topic}': {exc}") from exc
