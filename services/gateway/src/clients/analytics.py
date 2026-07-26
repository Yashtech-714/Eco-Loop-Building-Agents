"""
Analytics Service Client

Typed HTTP client wrapper for communicating with the Analytics Service.
"""

from __future__ import annotations

from typing import Any, Dict

from shared.http.client import ResilientHttpClient
from shared.logging import get_logger

logger = get_logger("gateway.clients.analytics")


class AnalyticsClient:
    """Gateway client for Analytics Service REST API."""

    def __init__(self, client: ResilientHttpClient) -> None:
        self.client = client

    async def get_dashboard(self) -> Dict[str, Any]:
        """Get aggregated dashboard record."""
        return await self.client.get("/analytics/dashboard")

    async def get_kpis(self) -> Dict[str, Any]:
        """Get latest KPIs."""
        return await self.client.get("/analytics/kpi")

    async def get_alerts(self) -> Dict[str, Any]:
        """Get active alerts."""
        return await self.client.get("/analytics/alerts")
