"""Stateless datetime utilities."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Optional


def utcnow() -> datetime:
    """Return the current UTC time as a timezone-aware datetime."""
    return datetime.now(timezone.utc)


def format_sim_time(sim_time: datetime) -> str:
    """Format a simulation timestamp for display (ISO 8601)."""
    return sim_time.strftime("%Y-%m-%dT%H:%M:%S")


def parse_sim_time(sim_time_str: str) -> Optional[datetime]:
    """Parse a simulation time string. Returns None on failure."""
    try:
        return datetime.fromisoformat(sim_time_str)
    except (ValueError, TypeError):
        return None


def timestep_to_hours(timestep: int, timesteps_per_hour: int) -> float:
    """Convert an EnergyPlus timestep index to elapsed hours."""
    return timestep / timesteps_per_hour


def hours_to_timestep(hours: float, timesteps_per_hour: int) -> int:
    """Convert elapsed hours to the nearest EnergyPlus timestep index."""
    return int(hours * timesteps_per_hour)
