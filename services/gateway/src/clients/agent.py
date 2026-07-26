"""
Agent Service Client

Typed HTTP client wrapper for communicating with the Agent Service.
"""

from __future__ import annotations

from typing import Any, Dict

from shared.http.client import ResilientHttpClient
from shared.logging import get_logger

logger = get_logger("gateway.clients.agent")


class AgentClient:
    """Gateway client for Agent Service REST API."""

    def __init__(self, client: ResilientHttpClient) -> None:
        self.client = client

    async def get_status(self) -> Dict[str, Any]:
        """Get agent status."""
        return await self.client.get("/agent/status")

    async def list_decisions(self) -> Dict[str, Any]:
        """List recent agent decisions."""
        return await self.client.get("/agent/decisions")

    async def get_reasoning(self, decision_id: str) -> Dict[str, Any]:
        """Get reasoning trace."""
        return await self.client.get(f"/agent/reasoning/{decision_id}")
