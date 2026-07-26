"""
Base Redis Event Consumer

Abstract base class for Redis Consumer Groups listening to Redis Streams topics.
Handles message acknowledgement (XACK), background consumption loop, and error recovery.

NOTE: Python erases generic type parameters at runtime, so EventEnvelope[T].from_redis_dict()
cannot instantiate the correct concrete model type T. This module uses a RawEnvelope dataclass
that passes raw JSON strings to handlers; each consumer parses its own BuildingMetrics/AgentDecision
model directly from the raw data.
"""

from __future__ import annotations

import asyncio
from dataclasses import dataclass, field
from typing import Any, Callable, Generic, Optional, TypeVar

from pydantic import BaseModel

from shared.events.topics import CONSUMER_GROUP
from shared.logging import get_logger
from shared.redis.connection import RedisConnectionManager

logger = get_logger("redis.consumer")

T = TypeVar("T", bound=BaseModel)


@dataclass
class RawEnvelope:
    """
    Lightweight envelope passed to consumer handlers.
    Each consumer is responsible for parsing .raw_data JSON into the correct model type.
    """
    id: str = ""
    source: str = ""
    type: str = ""
    simulation_id: str = ""
    sequence: Optional[int] = None
    raw_data: str = "{}"        # Full envelope JSON (value of Redis 'data' field)
    raw_fields: dict = field(default_factory=dict)


class BaseRedisConsumer(Generic[T]):
    """
    Consumer group listener for Redis Streams.
    Handlers receive a RawEnvelope; parse the specific payload model inside the handler.
    """

    def __init__(
        self,
        connection_manager: RedisConnectionManager,
        stream_name: str,
        consumer_name: str,
        group_name: str = CONSUMER_GROUP,
        block_ms: int = 1000,
    ) -> None:
        self._connection_manager = connection_manager
        self.stream_name = stream_name
        self.consumer_name = consumer_name
        self.group_name = group_name
        self.block_ms = block_ms

        self._is_running = False
        self._consumer_task: Optional[asyncio.Task] = None
        self._handler: Optional[Callable[[RawEnvelope], Any]] = None

    def register_handler(self, handler: Callable[[RawEnvelope], Any]) -> None:
        """Register event handler callback."""
        self._handler = handler

    async def ensure_group(self) -> None:
        """Create Redis stream consumer group if it does not already exist."""
        client = await self._connection_manager.get_client()
        try:
            await client.xgroup_create(
                name=self.stream_name,
                groupname=self.group_name,
                id="0",
                mkstream=True,
            )
            logger.info("redis_consumer_group_created", stream=self.stream_name, group=self.group_name)
        except Exception as exc:
            if "BUSYGROUP" in str(exc):
                pass  # Group already exists
            else:
                logger.warning("redis_xgroup_create_failed", error=str(exc))

    async def start_listening(self) -> None:
        """Start consumer background listening loop."""
        if self._is_running:
            return
        await self.ensure_group()
        self._is_running = True
        self._consumer_task = asyncio.create_task(self._consume_loop())
        logger.info("redis_consumer_started", stream=self.stream_name, consumer=self.consumer_name)

    async def stop_listening(self) -> None:
        """Stop consumer loop gracefully."""
        self._is_running = False
        if self._consumer_task:
            self._consumer_task.cancel()
            try:
                await self._consumer_task
            except asyncio.CancelledError:
                pass
            self._consumer_task = None
        logger.info("redis_consumer_stopped", stream=self.stream_name)

    async def _consume_loop(self) -> None:
        """Background consumption loop using XREADGROUP."""
        client = await self._connection_manager.get_client()

        while self._is_running:
            try:
                response = await client.xreadgroup(
                    groupname=self.group_name,
                    consumername=self.consumer_name,
                    streams={self.stream_name: ">"},
                    count=10,
                    block=self.block_ms,
                )

                if not response:
                    await asyncio.sleep(0.01)
                    continue

                for stream_key, messages in response:
                    for msg_id, msg_data in messages:
                        await self._process_message(client, msg_id, msg_data)

            except asyncio.CancelledError:
                break
            except Exception as exc:
                logger.error("redis_consume_loop_error", stream=self.stream_name, error=str(exc))
                await asyncio.sleep(1.0)

    async def _process_message(self, client: Any, msg_id: str, msg_data: dict) -> None:
        """
        Build a RawEnvelope from Redis fields and invoke the registered handler.
        Passes raw JSON strings — avoids Python generic type-erasure bugs.
        """
        try:
            # Decode bytes keys/values (redis-py may return bytes in some modes)
            decoded: dict = {}
            for k, v in msg_data.items():
                dk = k.decode() if isinstance(k, bytes) else str(k)
                dv = v.decode() if isinstance(v, bytes) else str(v)
                decoded[dk] = dv

            seq_raw = decoded.get("sequence", "")
            envelope = RawEnvelope(
                id=decoded.get("id", ""),
                source=decoded.get("source", ""),
                type=decoded.get("type", ""),
                simulation_id=decoded.get("simulation_id", ""),
                sequence=int(seq_raw) if seq_raw and seq_raw.isdigit() else None,
                raw_data=decoded.get("data", "{}"),
                raw_fields=decoded,
            )

            if self._handler:
                res = self._handler(envelope)
                if asyncio.iscoroutine(res):
                    await res

            await client.xack(self.stream_name, self.group_name, msg_id)

        except Exception as exc:
            logger.error("redis_message_processing_failed", msg_id=msg_id, error=str(exc))
