"""
LangGraph Agent State Schema

Typed dictionary representing the global execution state flowing through nodes in the
LangGraph state machine for each cognitive decision cycle.
"""

from __future__ import annotations

import uuid
from typing import Any, Dict, List, Optional, TypedDict

from shared.contracts.agent import AgentDecision, AgentObjective, ToolCall
from shared.contracts.control import ControlAction, SetpointCommand
from shared.contracts.metrics import BuildingMetrics


class AgentState(TypedDict, total=False):
    """LangGraph agent state schema passed between nodes."""

    # Context & Identifiers
    simulation_id: uuid.UUID
    timestep: int
    active_objectives: List[AgentObjective]

    # Incoming Telemetry
    metrics: Optional[BuildingMetrics]
    memory_summaries: List[str]

    # Reasoning Stage
    system_prompt: str
    user_prompt: str
    raw_llm_response: str
    proposed_setpoints: Dict[str, float]
    explanation: str
    confidence_score: float

    # Tool Execution & Validation
    tool_calls: List[ToolCall]
    validated_commands: List[SetpointCommand]
    validation_violations: List[str]
    is_validated: bool
    actuation_success: bool

    # Output Decision & Reflection
    decision: Optional[AgentDecision]
    validated_action: Optional[ControlAction]
    quality_score: float
    reflection_text: str
    is_hallucination: bool

    # Execution Metadata
    retry_count: int
    error: Optional[str]
