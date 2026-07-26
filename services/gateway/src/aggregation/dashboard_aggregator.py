"""
Dashboard API Aggregator Module

Aggregates response data from Simulation Service, Agent Service, and Analytics Service
in parallel using asyncio.gather() to serve a single unified GET /api/v1/dashboard response payload.
"""

from __future__ import annotations

import asyncio
from typing import Any, Dict

from shared.logging import get_logger
from src.clients.agent import AgentClient
from src.clients.analytics import AnalyticsClient
from src.clients.simulation import SimulationClient

logger = get_logger("gateway.aggregation")


class DashboardAggregator:
    """Aggregates multi-service REST calls for single-page dashboard rendering."""

    def __init__(
        self,
        sim_client: SimulationClient,
        agent_client: AgentClient,
        analytics_client: AnalyticsClient,
    ) -> None:
        self.sim_client = sim_client
        self.agent_client = agent_client
        self.analytics_client = analytics_client

    async def aggregate_dashboard(self) -> Dict[str, Any]:
        """Query downstream services concurrently and assemble unified response payload."""
        sim_status_task = self._safe_call(self.sim_client.get_status())
        live_metrics_task = self._safe_call(self.sim_client.get_live_metrics())
        agent_status_task = self._safe_call(self.agent_client.get_status())
        decisions_task = self._safe_call(self.agent_client.list_decisions())
        analytics_dash_task = self._safe_call(self.analytics_client.get_dashboard())
        alerts_task = self._safe_call(self.analytics_client.get_alerts())

        results = await asyncio.gather(
            sim_status_task,
            live_metrics_task,
            agent_status_task,
            decisions_task,
            analytics_dash_task,
            alerts_task,
        )

        sim_status, live_metrics, agent_status, decisions, analytics_dash, alerts = results

        return {
            "simulation": {
                "status": sim_status.get("data") if isinstance(sim_status, dict) else None,
                "live_metrics": live_metrics.get("data") if isinstance(live_metrics, dict) else None,
            },
            "agent": {
                "status": agent_status.get("data") if isinstance(agent_status, dict) else None,
                "recent_decisions": decisions.get("data") if isinstance(decisions, dict) else [],
            },
            "analytics": {
                "dashboard_record": analytics_dash.get("data") if isinstance(analytics_dash, dict) else None,
                "alerts": alerts.get("data") if isinstance(alerts, dict) else [],
            },
        }

    async def _safe_call(self, coro: Any) -> Dict[str, Any]:
        """Safely execute downstream API call with fallback on failure."""
        try:
            res = await coro
            return res if isinstance(res, dict) else {"data": res}
        except Exception as exc:
            logger.warning("aggregator_downstream_call_failed", error=str(exc))
            return {"data": None, "error": str(exc)}
