"""
Redis Event Serializer

JSON serializer/deserializer for converting Pydantic event models to and from Redis Stream hash formats.
"""

from __future__ import annotations

from typing import Any, TypeVar

from pydantic import BaseModel

from shared.interfaces.base import Serializer

T = TypeVar("T", bound=BaseModel)


class JsonEventSerializer(Serializer[T]):
    """Default Pydantic v2 JSON serializer for Redis events."""

    def serialize(self, obj: T) -> str:
        return obj.model_dump_json()

    def deserialize(self, data: str, target_cls: type[T]) -> T:
        return target_cls.model_validate_json(data)
