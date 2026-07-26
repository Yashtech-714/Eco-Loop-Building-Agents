"""
Gateway Orchestrator Engine

Core orchestrator facade managing request routing, authentication verification,
RBAC authorization checking, and upstream service forwarding.
"""

from __future__ import annotations

from typing import Any, Dict, Optional

from shared.logging import get_logger
from src.aggregation.dashboard_aggregator import DashboardAggregator
from src.auth.jwt import JWTAuthManager
from src.clients.agent import AgentClient
from src.clients.analytics import AnalyticsClient
from src.clients.simulation import SimulationClient
from src.discovery.registry import ServiceRegistry

logger = get_logger("gateway.orchestrator")


class GatewayOrchestrator:
    """Facade orchestrating API Gateway operations and downstream communication."""

    def __init__(
        self,
        auth_manager: JWTAuthManager,
        registry: ServiceRegistry,
        sim_client: SimulationClient,
        agent_client: AgentClient,
        analytics_client: AnalyticsClient,
    ) -> None:
        self.auth_manager = auth_manager
        self.registry = registry
        self.sim_client = sim_client
        self.agent_client = agent_client
        self.analytics_client = analytics_client

        self.aggregator = DashboardAggregator(
            sim_client=sim_client,
            agent_client=agent_client,
            analytics_client=analytics_client,
        )

    async def get_aggregated_dashboard(self) -> Dict[str, Any]:
        """Delegate unified dashboard aggregation."""
        return await self.aggregator.aggregate_dashboard()
