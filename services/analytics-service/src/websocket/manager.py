"""
WebSocket Live Telemetry Connection Manager

Manages active client WebSocket connections, heartbeat pings, and broadcasts
live DashboardRecord KPI payloads to connected frontend dashboard clients.
"""

from __future__ import annotations

from typing import List

from fastapi import WebSocket
from shared.contracts.analytics import DashboardRecord
from shared.logging import get_logger

logger = get_logger("analytics.websocket")


class ConnectionManager:
    """Manager handling client WebSocket connections and live broadcasting."""

    def __init__(self) -> None:
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket) -> None:
        """Accept incoming client WebSocket connection."""
        await websocket.accept()
        self.active_connections.append(websocket)
        logger.info("websocket_client_connected", total_connected=len(self.active_connections))

    def disconnect(self, websocket: WebSocket) -> None:
        """Disconnect client WebSocket connection."""
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
            logger.info("websocket_client_disconnected", total_connected=len(self.active_connections))

    async def broadcast_dashboard(self, record: DashboardRecord) -> None:
        """Broadcast live DashboardRecord JSON payload to all active client connections."""
        if not self.active_connections:
            return

        payload_json = record.model_dump_json()
        disconnected: List[WebSocket] = []

        for ws in self.active_connections:
            try:
                await ws.send_text(payload_json)
            except Exception as exc:
                logger.warning("websocket_send_failed", error=str(exc))
                disconnected.append(ws)

        for ws in disconnected:
            self.disconnect(ws)
