"""
Agent Contracts

Pydantic models for agent decisions, reasoning chains, and tool calls.
Shared between: Agent Service, Analytics Service, API Gateway, Dashboard.
"""

from __future__ import annotations

import uuid
from datetime import datetime
from enum import Enum
from typing import Any, Optional

from pydantic import BaseModel, Field


class AgentObjective(str, Enum):
    """Named optimization objectives the agent can pursue."""

    MINIMIZE_ENERGY = "MINIMIZE_ENERGY"
    MAINTAIN_COMFORT = "MAINTAIN_COMFORT"
    REDUCE_PEAK_DEMAND = "REDUCE_PEAK_DEMAND"
    REDUCE_CARBON = "REDUCE_CARBON"
    PRE_CONDITION = "PRE_CONDITION"
    EMERGENCY_COMFORT = "EMERGENCY_COMFORT"


class ToolCall(BaseModel):
    """A single tool invocation made by the LLM during reasoning."""

    tool_name: str = Field(..., description="Registered tool name")
    arguments: dict[str, Any] = Field(default_factory=dict, description="Tool arguments")
    result: Optional[Any] = Field(None, description="Tool return value")
    success: bool = Field(True, description="Whether the tool executed successfully")
    error_message: Optional[str] = Field(None, description="Error details if success=False")
    latency_ms: int = Field(0, ge=0, description="Tool execution time (ms)")


class ReasoningStep(BaseModel):
    """A single step in the agent's chain-of-thought reasoning."""

    step_index: int = Field(..., ge=0)
    thought: str = Field(..., description="Agent's reasoning at this step")
    tool_calls: list[ToolCall] = Field(default_factory=list, description="Tools called this step")


class AgentDecision(BaseModel):
    """
    Complete record of one agent decision cycle.

    Contains the full reasoning chain, tool calls, proposed and validated
    control actions, and performance metadata.
    """

    # Identifiers
    decision_id: uuid.UUID = Field(default_factory=uuid.uuid4)
    simulation_id: uuid.UUID = Field(..., description="Parent simulation run")
    timestep: int = Field(..., ge=0, description="Simulation timestep this decision covers")

    # Cognitive context
    active_objectives: list[AgentObjective] = Field(
        default_factory=list, description="Objectives active this step"
    )
    memory_context_size: int = Field(0, ge=0, description="Number of memory entries used")

    # Reasoning
    reasoning_chain: list[ReasoningStep] = Field(
        default_factory=list, description="Step-by-step reasoning"
    )
    reasoning_summary: str = Field("", description="Condensed reasoning summary")

    # Output
    explanation: str = Field("", description="Human-readable decision explanation for dashboard")
    confidence_score: float = Field(0.0, ge=0.0, le=1.0, description="LLM self-rated confidence")

    # LLM performance metadata
    llm_model: str = Field("", description="LLM model identifier (e.g. qwen2.5:7b)")
    prompt_tokens: int = Field(0, ge=0)
    completion_tokens: int = Field(0, ge=0)
    inference_latency_ms: int = Field(0, ge=0)
    total_step_latency_ms: int = Field(0, ge=0)

    # Timestamps
    created_at: datetime = Field(default_factory=datetime.utcnow)


class AgentStatus(BaseModel):
    """Current operational status of the Agent Service."""

    is_running: bool = Field(False, description="Whether the agent control loop is active")
    simulation_id: Optional[uuid.UUID] = Field(None, description="Active simulation run ID")
    current_timestep: int = Field(0)
    active_objectives: list[AgentObjective] = Field(default_factory=list)
    decisions_made: int = Field(0, ge=0, description="Total decisions this run")
    last_decision_at: Optional[datetime] = Field(None)
    llm_model: str = Field("", description="Currently loaded LLM model")
    llm_available: bool = Field(False, description="Whether Ollama is reachable")
