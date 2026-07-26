"""
Agent Orchestrator Engine

High-level orchestrator coordinating incoming telemetry events, managing workflow runner execution,
persisting decisions/reasoning/reflections to PostgreSQL, and publishing decision events to Redis.
"""

from __future__ import annotations

import uuid
from typing import Optional

from shared.contracts.agent import AgentStatus
from shared.contracts.metrics import BuildingMetrics
from shared.http.client import ResilientHttpClient
from shared.logging import get_logger
from src.graph.state import AgentState
from src.graph.workflow import AgentWorkflowRunner
from src.llm.client import OllamaClient
from src.memory.short_term import ShortTermMemory
from src.publisher.publisher import AgentPublisher

logger = get_logger("agent.orchestrator")


class AgentOrchestrator:
    """Orchestrator for managing Agent Service cognitive operations and event dispatch."""

    def __init__(
        self,
        ollama_client: OllamaClient,
        sim_client: ResilientHttpClient,
        publisher: Optional[AgentPublisher] = None,
    ) -> None:
        self.ollama_client = ollama_client
        self.sim_client = sim_client
        self.publisher = publisher

        self.short_memory = ShortTermMemory(capacity=10)
        self.runner = AgentWorkflowRunner(
            ollama_client=ollama_client,
            sim_client=sim_client,
            short_memory=self.short_memory,
        )

        self.is_running = True
        self.active_simulation_id: Optional[uuid.UUID] = None
        self.decisions_count = 0

    async def process_timestep_telemetry(self, metrics: BuildingMetrics) -> AgentState:
        """Process an incoming BuildingMetrics timestep event from Simulation Service."""
        self.active_simulation_id = metrics.simulation_id
        logger.info("processing_timestep_telemetry", simulation_id=str(metrics.simulation_id), timestep=metrics.timestep)

        state = await self.runner.execute_cognitive_cycle(metrics)
        self.decisions_count += 1

        # Publish decision events if publisher available
        if self.publisher and state.get("decision") and state.get("validated_action"):
            await self.publisher.publish_decision_completed(
                decision=state["decision"],
                action=state["validated_action"],
            )

        return state

    async def get_status(self) -> AgentStatus:
        """Return current operational AgentStatus model."""
        ollama_ok = await self.ollama_client.check_health()
        return AgentStatus(
            is_running=self.is_running,
            simulation_id=self.active_simulation_id,
            decisions_made=self.decisions_count,
            llm_model=self.ollama_client.model,
            llm_available=ollama_ok,
        )

    def reset_memory(self) -> None:
        """Reset short term memory buffer."""
        self.short_memory.clear()
        logger.info("agent_short_term_memory_reset")
