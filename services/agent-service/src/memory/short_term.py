"""
Short-Term & Long-Term Agent Memory System

Manages recent decision ring buffer windowing (ShortTermMemory) and persistent,
summarized optimization history (LongTermMemory).
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Optional

from shared.contracts.agent import AgentDecision
from shared.contracts.metrics import BuildingMetrics
from shared.utils import utcnow


@dataclass
class MemoryEntry:
    """A single decision & telemetry entry stored in memory."""

    timestep: int
    metrics: BuildingMetrics
    decision: AgentDecision
    outcome_delta_kwh: Optional[float] = None
    created_at: datetime = field(default_factory=utcnow)


class ShortTermMemory:
    """Ring buffer holding recent agent decisions and telemetry outcomes."""

    def __init__(self, capacity: int = 10) -> None:
        self.capacity = capacity
        self._history: deque[MemoryEntry] = deque(maxlen=capacity)

    def add_entry(self, entry: MemoryEntry) -> None:
        """Add decision entry to short term memory."""
        self._history.append(entry)

    def get_recent_summaries(self, count: int = 3) -> List[str]:
        """Format recent decisions into text context for prompt injection."""
        recent = list(self._history)[-count:]
        summaries = []
        for item in recent:
            summaries.append(
                f"Timestep {item.timestep}: {item.decision.explanation} "
                f"(Confidence: {item.decision.confidence_score:.2f})"
            )
        return summaries

    def clear(self) -> None:
        """Flush short term memory."""
        self._history.clear()


class LongTermMemory:
    """Persistent memory interface for historical optimization patterns."""

    def __init__(self) -> None:
        self._patterns: Dict[str, str] = {}

    def get_pattern(self, key: str) -> Optional[str]:
        """Retrieve stored long term optimization pattern."""
        return self._patterns.get(key)

    def store_pattern(self, key: str, summary: str) -> None:
        """Store identified optimization pattern."""
        self._patterns[key] = summary
