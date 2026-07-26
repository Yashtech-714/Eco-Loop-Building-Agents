"""
Abstract Base Interfaces & Protocols

Defines fundamental platform interfaces used across all microservices:
- Publisher & Consumer
- Repository & UnitOfWork
- Service & Validator
- HealthCheck
- Serializer & Cache
- ConfigurationProvider & LoggerProvider
"""

from __future__ import annotations

import abc
from typing import Any, Generic, Optional, Sequence, TypeVar

T = TypeVar("T")
ID = TypeVar("ID")


# ---------------------------------------------------------------------------
# Core Service & Validation Interfaces
# ---------------------------------------------------------------------------


class Service(abc.ABC):
    """Abstract marker base class for business service logic components."""

    @abc.abstractmethod
    async def initialize(self) -> None:
        """Initialize service resources."""
        pass

    @abc.abstractmethod
    async def shutdown(self) -> None:
        """Cleanup service resources."""
        pass


class Validator(abc.ABC, Generic[T]):
    """Abstract interface for domain object validation."""

    @abc.abstractmethod
    async def validate(self, target: T) -> bool:
        """Validate target entity. Returns True if valid, raises exception if invalid."""
        pass


# ---------------------------------------------------------------------------
# Data & Persistence Interfaces
# ---------------------------------------------------------------------------


class Repository(abc.ABC, Generic[T, ID]):
    """Abstract generic repository interface for CRUD and data access."""

    @abc.abstractmethod
    async def get_by_id(self, entity_id: ID) -> Optional[T]:
        """Fetch entity by ID."""
        pass

    @abc.abstractmethod
    async def list_all(self, limit: int = 100, offset: int = 0) -> Sequence[T]:
        """Fetch paginated list of entities."""
        pass

    @abc.abstractmethod
    async def add(self, entity: T) -> T:
        """Persist new entity."""
        pass

    @abc.abstractmethod
    async def update(self, entity: T) -> T:
        """Update existing entity."""
        pass

    @abc.abstractmethod
    async def delete(self, entity_id: ID) -> bool:
        """Delete entity by ID."""
        pass


# ---------------------------------------------------------------------------
# Messaging & Event Interfaces
# ---------------------------------------------------------------------------


class Publisher(abc.ABC, Generic[T]):
    """Abstract interface for event publishing."""

    @abc.abstractmethod
    async def publish(self, topic: str, event: T) -> str:
        """Publish event to topic/stream. Returns published message ID."""
        pass


class Consumer(abc.ABC, Generic[T]):
    """Abstract interface for event consumption."""

    @abc.abstractmethod
    async def start_listening(self) -> None:
        """Begin consuming events loop."""
        pass

    @abc.abstractmethod
    async def stop_listening(self) -> None:
        """Stop consuming events loop."""
        pass


# ---------------------------------------------------------------------------
# Cache & Serialization Interfaces
# ---------------------------------------------------------------------------


class Cache(abc.ABC):
    """Abstract key-value cache interface."""

    @abc.abstractmethod
    async def get(self, key: str) -> Optional[Any]:
        """Retrieve cached value."""
        pass

    @abc.abstractmethod
    async def set(self, key: str, value: Any, ttl_seconds: Optional[int] = None) -> bool:
        """Store value in cache."""
        pass

    @abc.abstractmethod
    async def delete(self, key: str) -> bool:
        """Remove value from cache."""
        pass


class Serializer(abc.ABC, Generic[T]):
    """Abstract serializer interface."""

    @abc.abstractmethod
    def serialize(self, obj: T) -> str:
        """Serialize object to string."""
        pass

    @abc.abstractmethod
    def deserialize(self, data: str, target_cls: type[T]) -> T:
        """Deserialize string to object."""
        pass


# ---------------------------------------------------------------------------
# Observability & Infrastructure Interfaces
# ---------------------------------------------------------------------------


class HealthCheck(abc.ABC):
    """Abstract health check component interface."""

    @property
    @abc.abstractmethod
    def name(self) -> str:
        """Component name."""
        pass

    @abc.abstractmethod
    async def check_health(self) -> dict[str, Any]:
        """Perform health check and return status dictionary."""
        pass


class ConfigurationProvider(abc.ABC, Generic[T]):
    """Abstract configuration provider interface."""

    @abc.abstractmethod
    def get_config(self) -> T:
        """Get service configuration instance."""
        pass


class LoggerProvider(abc.ABC):
    """Abstract logger provider interface."""

    @abc.abstractmethod
    def get_logger(self, name: str) -> Any:
        """Get logger instance by name."""
        pass
