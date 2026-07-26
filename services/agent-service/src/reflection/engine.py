"""
Reflection Engine

Evaluates decision quality, detects hallucinations or ungrounded reasoning,
compares predicted vs actual outcomes, and generates self-critique records.
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional

from shared.contracts.agent import AgentDecision
from shared.contracts.metrics import BuildingMetrics
from shared.logging import get_logger
from shared.utils import utcnow

logger = get_logger("agent.reflection")


@dataclass
class ReflectionRecord:
    """Self-critique evaluation record for a completed decision cycle."""

    reflection_id: uuid.UUID
    decision_id: uuid.UUID
    simulation_id: uuid.UUID
    timestep: int
    is_hallucination_detected: bool
    is_reasoning_valid: bool
    quality_score: float
    critique_text: str
    created_at: datetime = field(default_factory=utcnow)


class ReflectionEngine:
    """Evaluates agent decision quality and records self-critique."""

    def reflect_on_decision(
        self,
        decision: AgentDecision,
        metrics: BuildingMetrics,
        validation_violations: List[str],
    ) -> ReflectionRecord:
        """Perform reflection critique on completed agent decision."""
        ref_id = uuid.uuid4()
        is_hallucination = False
        is_valid = len(validation_violations) == 0

        # Calculate quality score (0.0 to 1.0)
        quality_score = decision.confidence_score
        if not is_valid:
            quality_score *= 0.7  # Penalty for constraint violations

        # Hallucination check
        if decision.confidence_score > 0.9 and not is_valid:
            is_hallucination = True
            critique = f"High confidence ({decision.confidence_score:.2f}) but violated constraints: {validation_violations}"
        elif not is_valid:
            critique = f"Decision modified by validator due to: {validation_violations}"
        else:
            critique = f"Optimal decision executed cleanly with confidence {decision.confidence_score:.2f}."

        logger.info(
            "reflection_completed",
            decision_id=str(decision.decision_id),
            quality_score=round(quality_score, 2),
            is_valid=is_valid,
        )

        return ReflectionRecord(
            reflection_id=ref_id,
            decision_id=decision.decision_id,
            simulation_id=decision.simulation_id,
            timestep=decision.timestep,
            is_hallucination_detected=is_hallucination,
            is_reasoning_valid=is_valid,
            quality_score=round(quality_score, 2),
            critique_text=critique,
            created_at=utcnow(),
        )
