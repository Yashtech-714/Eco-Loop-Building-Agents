"""
WebSocket Live Telemetry Route

Provides /ws/live WebSocket endpoint for streaming live telemetry and KPI broadcasts
to connected frontend dashboard clients.
"""

from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from shared.logging import get_logger

logger = get_logger("analytics.ws_routes")

router = APIRouter(tags=["websocket"])


@router.websocket("/ws/live")
async def live_dashboard_ws(websocket: WebSocket) -> None:
    """WebSocket endpoint for live dashboard telemetry streaming."""
    ws_manager = websocket.app.state.ws_manager
    await ws_manager.connect(websocket)

    try:
        while True:
            # Keep connection open and receive heartbeat messages from client
            data = await websocket.receive_text()
            logger.debug("websocket_received_ping", client=websocket.client, data=data)
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket)
    except Exception as exc:
        logger.warning("websocket_connection_error", error=str(exc))
        ws_manager.disconnect(websocket)
