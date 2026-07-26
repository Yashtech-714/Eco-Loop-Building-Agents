"""
Metrics Ring Buffer

Fixed-size circular buffer for storing a rolling window of recent BuildingMetrics snapshots.
Provides fast O(1) appending and retrieval for live metrics APIs without querying database.
"""

from __future__ import annotations

from collections import deque
from typing import List, Optional

from shared.contracts.metrics import BuildingMetrics


class MetricsRingBuffer:
    """Fixed-size rolling ring buffer for BuildingMetrics objects."""

    def __init__(self, capacity: int = 100) -> None:
        self.capacity = capacity
        self._buffer: deque[BuildingMetrics] = deque(maxlen=capacity)

    def append(self, metrics: BuildingMetrics) -> None:
        """Add new metrics object to ring buffer."""
        self._buffer.append(metrics)

    def get_latest(self) -> Optional[BuildingMetrics]:
        """Get most recent metrics object, or None if empty."""
        return self._buffer[-1] if self._buffer else None

    def get_history(self, limit: Optional[int] = None) -> List[BuildingMetrics]:
        """Get list of recent metrics objects ordered from oldest to newest."""
        items = list(self._buffer)
        if limit and limit < len(items):
            return items[-limit:]
        return items

    def clear(self) -> None:
        """Clear all stored metrics."""
        self._buffer.clear()

    def __len__(self) -> int:
        return len(self._buffer)
