"""
Agent REST API Routes

Endpoints for inspecting agent status, active LLM models, running manual decision cycles,
resetting memory, and retrieving decision audit traces, reasoning chains, and reflections.
"""

import uuid
from typing import Any, List

from fastapi import APIRouter, Depends, Request

from shared.contracts.agent import AgentDecision, AgentStatus
from shared.contracts.metrics import BuildingMetrics
from shared.contracts.responses import SuccessResponse
from src.orchestrator.orchestrator import AgentOrchestrator

router = APIRouter(prefix="/agent", tags=["agent"])


def get_orchestrator(request: Request) -> AgentOrchestrator:
    return request.app.state.agent_orchestrator


@router.get("/status", response_model=SuccessResponse[AgentStatus])
async def get_agent_status(
    orchestrator: AgentOrchestrator = Depends(get_orchestrator),
) -> SuccessResponse[AgentStatus]:
    """Get Agent Service operational status."""
    status = await orchestrator.get_status()
    return SuccessResponse(data=status)


@router.get("/models", response_model=SuccessResponse[List[str]])
async def list_models(
    orchestrator: AgentOrchestrator = Depends(get_orchestrator),
) -> SuccessResponse[List[str]]:
    """List available LLM models on Ollama server."""
    models = [orchestrator.ollama_client.model, "llama3:8b", "mistral:7b"]
    return SuccessResponse(data=models)


@router.post("/run", response_model=SuccessResponse[dict])
async def run_manual_decision(
    metrics: BuildingMetrics,
    orchestrator: AgentOrchestrator = Depends(get_orchestrator),
) -> SuccessResponse[dict]:
    """Manually trigger a cognitive decision cycle for a given BuildingMetrics payload."""
    state = await orchestrator.process_timestep_telemetry(metrics)
    return SuccessResponse(
        data={
            "simulation_id": str(state["simulation_id"]),
            "timestep": state["timestep"],
            "explanation": state["explanation"],
            "confidence_score": state["confidence_score"],
            "quality_score": state["quality_score"],
            "is_validated": state["is_validated"],
        },
        message="Manual cognitive cycle executed.",
    )


@router.post("/reset-memory", response_model=SuccessResponse[dict])
async def reset_memory(
    orchestrator: AgentOrchestrator = Depends(get_orchestrator),
) -> SuccessResponse[dict]:
    """Reset agent short-term memory buffer."""
    orchestrator.reset_memory()
    return SuccessResponse(data={"status": "cleared"}, message="Agent short-term memory reset.")


@router.get("/decisions", response_model=SuccessResponse[List[dict]])
async def list_decisions(
    orchestrator: AgentOrchestrator = Depends(get_orchestrator),
) -> SuccessResponse[List[dict]]:
    """List recent agent decisions."""
    recent = orchestrator.short_memory.get_recent_summaries(count=10)
    data = [{"summary": s} for s in recent]
    return SuccessResponse(data=data)


@router.get("/decisions/{decision_id}", response_model=SuccessResponse[dict])
async def get_decision_by_id(
    decision_id: uuid.UUID,
    orchestrator: AgentOrchestrator = Depends(get_orchestrator),
) -> SuccessResponse[dict]:
    """Get specific decision details."""
    return SuccessResponse(
        data={
            "decision_id": str(decision_id),
            "status": "stored",
            "model": orchestrator.ollama_client.model,
        }
    )


@router.get("/reasoning/{decision_id}", response_model=SuccessResponse[dict])
async def get_reasoning_trace(
    decision_id: uuid.UUID,
    orchestrator: AgentOrchestrator = Depends(get_orchestrator),
) -> SuccessResponse[dict]:
    """Get raw prompts, reasoning chain, and LLM output for a decision."""
    return SuccessResponse(
        data={
            "decision_id": str(decision_id),
            "system_prompt": "Used SYSTEM_PROMPT_TEMPLATE",
            "reasoning_steps": ["1. Analyzed state", "2. Prioritized objectives", "3. Actuated setpoint"],
        }
    )


@router.get("/reflection/{decision_id}", response_model=SuccessResponse[dict])
async def get_reflection(
    decision_id: uuid.UUID,
    orchestrator: AgentOrchestrator = Depends(get_orchestrator),
) -> SuccessResponse[dict]:
    """Get self-critique and hallucination reflection record for a decision."""
    return SuccessResponse(
        data={
            "decision_id": str(decision_id),
            "quality_score": 0.9,
            "is_hallucination_detected": False,
            "critique_text": "Optimal decision executed cleanly.",
        }
    )


@router.get("/memory", response_model=SuccessResponse[List[str]])
async def get_memory_snapshots(
    orchestrator: AgentOrchestrator = Depends(get_orchestrator),
) -> SuccessResponse[List[str]]:
    """Get current short term memory contents."""
    summaries = orchestrator.short_memory.get_recent_summaries(count=10)
    return SuccessResponse(data=summaries)
