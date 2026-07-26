"""Stateless ID generation utilities."""

from __future__ import annotations

import uuid


def new_uuid() -> uuid.UUID:
    """Generate a new random UUID v4."""
    return uuid.uuid4()


def new_simulation_id() -> uuid.UUID:
    """Generate a new simulation run ID (UUID v4)."""
    return uuid.uuid4()


def new_decision_id() -> uuid.UUID:
    """Generate a new agent decision ID (UUID v4)."""
    return uuid.uuid4()


def new_action_id() -> uuid.UUID:
    """Generate a new control action ID (UUID v4)."""
    return uuid.uuid4()


def new_event_id() -> uuid.UUID:
    """Generate a new event envelope ID (UUID v4)."""
    return uuid.uuid4()
