"""
Simulation Service Client

Typed HTTP client wrapper for communicating with the Simulation Service.
"""

from __future__ import annotations

from typing import Any, Dict, Optional

from shared.http.client import ResilientHttpClient
from shared.logging import get_logger

logger = get_logger("gateway.clients.simulation")


class SimulationClient:
    """Gateway client for Simulation Service REST API."""

    def __init__(self, client: ResilientHttpClient) -> None:
        self.client = client

    async def get_status(self) -> Dict[str, Any]:
        """Get simulation status."""
        return await self.client.get("/simulation/status")

    async def start_simulation(self, config_payload: Dict[str, Any]) -> Dict[str, Any]:
        """Start simulation."""
        return await self.client.post("/simulation/start", json_data=config_payload)

    async def stop_simulation(self) -> Dict[str, Any]:
        """Stop simulation."""
        return await self.client.post("/simulation/stop")

    async def pause_simulation(self) -> Dict[str, Any]:
        """Pause simulation."""
        return await self.client.post("/simulation/pause")

    async def resume_simulation(self) -> Dict[str, Any]:
        """Resume simulation."""
        return await self.client.post("/simulation/resume")

    async def get_live_metrics(self) -> Dict[str, Any]:
        """Get live metrics."""
        return await self.client.get("/metrics/live")
