"""
Reasoning Logger

Captures and persists full reasoning traces including raw system prompts, user prompts,
LLM completion tokens, tool calls, validation results, and execution latency.
"""

from __future__ import annotations

import uuid
from typing import Any, Dict, List, Optional

from shared.contracts.agent import AgentDecision, ToolCall
from shared.logging import get_logger

logger = get_logger("agent.reasoning_logger")


class ReasoningLogger:
    """Audit logger capturing full cognitive reasoning traces."""

    def log_trace(
        self,
        decision: AgentDecision,
        system_prompt: str,
        user_prompt: str,
        raw_llm_response: str,
        tool_calls: List[ToolCall],
        validation_violations: List[str],
    ) -> Dict[str, Any]:
        """Construct structured audit trace dictionary."""
        trace = {
            "trace_id": str(uuid.uuid4()),
            "decision_id": str(decision.decision_id),
            "simulation_id": str(decision.simulation_id),
            "timestep": decision.timestep,
            "system_prompt": system_prompt,
            "user_prompt": user_prompt,
            "raw_llm_response": raw_llm_response,
            "tool_calls": [tc.model_dump(mode="json") for tc in tool_calls],
            "validation_violations": validation_violations,
            "explanation": decision.explanation,
            "confidence_score": decision.confidence_score,
            "inference_latency_ms": decision.inference_latency_ms,
            "model": decision.llm_model,
        }

        logger.info(
            "reasoning_trace_logged",
            decision_id=str(decision.decision_id),
            simulation_id=str(decision.simulation_id),
            timestep=decision.timestep,
            latency_ms=decision.inference_latency_ms,
        )

        return trace
