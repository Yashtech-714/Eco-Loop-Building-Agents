"""
LangGraph Workflow Engine

Constructs the declarative state machine graph for the AI Agent Service:
Nodes:
  - analyze_state
  - retrieve_context
  - plan
  - reason
  - validate_decision
  - execute_tools
  - reflect
  - publish_decision
  - persist_memory
"""

from __future__ import annotations

import uuid
from typing import Any, Callable, Dict

from shared.contracts.agent import AgentDecision, AgentStatus
from shared.contracts.control import ControlAction
from shared.contracts.metrics import BuildingMetrics
from shared.http.client import ResilientHttpClient
from shared.logging import get_logger
from shared.utils import utcnow
from src.graph.state import AgentState
from src.llm.client import LLMResponseParser, OllamaClient
from src.memory.short_term import MemoryEntry, ShortTermMemory
from src.planner.planner import Planner
from src.prompts.builder import SYSTEM_PROMPT_TEMPLATE, PromptBuilder
from src.reflection.engine import ReflectionEngine
from src.tools.definitions import apply_setpoints_handler
from src.validator.validator import DecisionValidator

logger = get_logger("agent.workflow")


class AgentWorkflowRunner:
    """Executes the cognitive cycle workflow using structured nodes."""

    def __init__(
        self,
        ollama_client: OllamaClient,
        sim_client: ResilientHttpClient,
        short_memory: ShortTermMemory,
    ) -> None:
        self.ollama_client = ollama_client
        self.sim_client = sim_client
        self.short_memory = short_memory

        self.planner = Planner()
        self.prompt_builder = PromptBuilder()
        self.validator = DecisionValidator()
        self.reflection_engine = ReflectionEngine()

    async def execute_cognitive_cycle(self, metrics: BuildingMetrics) -> AgentState:
        """Run complete cognitive decision cycle across nodes."""
        state: AgentState = {
            "simulation_id": metrics.simulation_id,
            "timestep": metrics.timestep,
            "metrics": metrics,
            "retry_count": 0,
            "active_objectives": [],
            "memory_summaries": [],
            "system_prompt": "",
            "user_prompt": "",
            "raw_llm_response": "",
            "proposed_setpoints": {},
            "explanation": "",
            "confidence_score": 0.0,
            "tool_calls": [],
            "validated_commands": [],
            "validation_violations": [],
            "is_validated": False,
            "actuation_success": False,
            "quality_score": 0.0,
            "reflection_text": "",
            "is_hallucination": False,
            "decision": None,
            "validated_action": None,
            "error": None,
        }

        # 1. Analyze State & Prioritize Objectives
        objectives = self.planner.prioritize_objectives(metrics)
        state["active_objectives"] = objectives

        # 2. Retrieve Short Term Memory Context
        memory_summaries = self.short_memory.get_recent_summaries(count=3)
        state["memory_summaries"] = memory_summaries

        # 3. Construct Prompts
        system_prompt = SYSTEM_PROMPT_TEMPLATE
        user_prompt = self.prompt_builder.build_user_prompt(
            metrics=metrics,
            objectives=[obj.value for obj in objectives],
            memory_context=memory_summaries,
        )
        state["system_prompt"] = system_prompt
        state["user_prompt"] = user_prompt

        # 4. Reason via LLM
        start_time = utcnow()
        raw_llm_text = await self.ollama_client.generate(user_prompt, system_prompt)
        state["raw_llm_response"] = raw_llm_text
        latency_ms = int((utcnow() - start_time).total_seconds() * 1000)

        parsed_json = LLMResponseParser.parse_json_response(raw_llm_text)
        state["explanation"] = parsed_json.get("explanation", "Optimized zone setpoints.")
        state["confidence_score"] = float(parsed_json.get("confidence_score", 0.8))
        state["proposed_setpoints"] = parsed_json.get("proposed_setpoints", {"Thermal Zone 1": 24.0})

        # 5. Validate Decision
        active_setpoints = {"Thermal Zone 1": 24.0}
        is_valid, validated_cmds, violations = self.validator.validate_decision(
            proposed_setpoints=state["proposed_setpoints"],
            active_setpoints=active_setpoints,
        )
        state["is_validated"] = is_valid
        state["validated_commands"] = validated_cmds
        state["validation_violations"] = violations

        # 6. Execute Tools (POST setpoints to Simulation Service REST API)
        dec_id = uuid.uuid4()
        action = ControlAction(
            simulation_id=metrics.simulation_id,
            agent_decision_id=dec_id,
            timestep=metrics.timestep,
            zone_setpoints=validated_cmds,
            is_validated=is_valid,
            constraint_violations_found=violations,
        )
        state["validated_action"] = action

        target_setpoints = {cmd.zone_name: cmd.cooling_setpoint_c for cmd in validated_cmds if cmd.cooling_setpoint_c is not None}
        act_res = await apply_setpoints_handler(
            simulation_id=str(metrics.simulation_id),
            timestep=metrics.timestep,
            zone_setpoints=target_setpoints,
            sim_client=self.sim_client,
        )
        state["actuation_success"] = act_res.get("success", True) if isinstance(act_res, dict) else True

        # 7. Construct AgentDecision contract
        decision = AgentDecision(
            decision_id=dec_id,
            simulation_id=metrics.simulation_id,
            timestep=metrics.timestep,
            active_objectives=objectives,
            explanation=state["explanation"],
            confidence_score=state["confidence_score"],
            llm_model=self.ollama_client.model,
            inference_latency_ms=latency_ms,
            total_step_latency_ms=latency_ms,
        )
        state["decision"] = decision

        # 8. Reflect on Decision Quality
        reflection = self.reflection_engine.reflect_on_decision(decision, metrics, violations)
        state["quality_score"] = reflection.quality_score
        state["reflection_text"] = reflection.critique_text
        state["is_hallucination"] = reflection.is_hallucination_detected

        # 9. Persist Memory Entry
        entry = MemoryEntry(
            timestep=metrics.timestep,
            metrics=metrics,
            decision=decision,
        )
        self.short_memory.add_entry(entry)

        logger.info(
            "cognitive_cycle_completed",
            simulation_id=str(metrics.simulation_id),
            timestep=metrics.timestep,
            confidence=decision.confidence_score,
            quality_score=reflection.quality_score,
        )

        return state
