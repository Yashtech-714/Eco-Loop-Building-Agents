"""
CloudEvents-Compatible Event Envelope

All inter-service events are wrapped in this envelope before publishing
to Redis Streams. The envelope follows the CloudEvents 1.0 specification
to ensure compatibility with future Kafka + Schema Registry migration.

Reference: https://cloudevents.io/
"""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any, Generic, Optional, TypeVar

from pydantic import BaseModel, Field

T = TypeVar("T")


class EventEnvelope(BaseModel, Generic[T]):
    """
    CloudEvents 1.0 compatible event envelope.

    Every event published to Redis Streams is wrapped in this envelope.
    This ensures a consistent structure across all event types and enables
    schema evolution without breaking consumers.

    Kafka Migration:
        This envelope is compatible with CloudEvents-over-Kafka binding.
        Migration requires only changing the transport layer (Redis → Kafka),
        not the event structure.
    """

    # CloudEvents required fields
    id: uuid.UUID = Field(default_factory=uuid.uuid4, description="Unique event ID")
    source: str = Field(..., description="Service that emitted this event (e.g., 'simulation-service')")
    type: str = Field(..., description="Event type — matches Redis stream name")
    specversion: str = Field("1.0", description="CloudEvents specification version")
    time: datetime = Field(default_factory=datetime.utcnow, description="Event creation time (UTC)")

    # Platform-specific fields
    simulation_id: uuid.UUID = Field(..., description="The simulation run this event belongs to")
    sequence: Optional[int] = Field(None, ge=0, description="Timestep sequence number for ordering")

    # Payload
    data: T = Field(..., description="Event-specific payload")

    def to_redis_dict(self) -> dict[str, str]:
        """
        Serialize the envelope to a flat dict for Redis XADD.
        All values are strings as required by Redis Streams.
        """
        return {
            "id": str(self.id),
            "source": self.source,
            "type": self.type,
            "specversion": self.specversion,
            "time": self.time.isoformat(),
            "simulation_id": str(self.simulation_id),
            "sequence": str(self.sequence) if self.sequence is not None else "",
            "data": self.model_dump_json(),
        }

    @classmethod
    def from_redis_dict(cls, raw: dict[str, Any]) -> "EventEnvelope":  # type: ignore[override]
        """Deserialize an envelope from a Redis XREAD response."""
        return cls.model_validate_json(raw["data"])
