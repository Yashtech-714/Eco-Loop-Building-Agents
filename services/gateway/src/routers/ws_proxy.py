"""
WebSocket Reverse Proxy Route

Proxies WebSocket connection requests to Analytics Service /ws/live endpoint.
"""

import asyncio
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
import websockets

from shared.logging import get_logger

logger = get_logger("gateway.ws_proxy")

router = APIRouter(tags=["websocket-proxy"])


@router.websocket("/ws/{path:path}")
async def proxy_websocket(websocket: WebSocket, path: str) -> None:
    """Reverse proxy client WebSocket connections to Analytics Service."""
    await websocket.accept()
    upstream_url = f"ws://analytics-service:8003/ws/{path}"

    try:
        async with websockets.connect(upstream_url) as upstream_ws:
            async def forward_to_upstream():
                try:
                    while True:
                        msg = await websocket.receive_text()
                        await upstream_ws.send(msg)
                except Exception:
                    pass

            async def forward_to_client():
                try:
                    while True:
                        msg = await upstream_ws.recv()
                        await websocket.send_text(msg)
                except Exception:
                    pass

            await asyncio.gather(forward_to_upstream(), forward_to_client())
    except WebSocketDisconnect:
        logger.info("client_websocket_disconnected")
    except Exception as exc:
        logger.warning("websocket_proxy_failed", url=upstream_url, error=str(exc))
        await websocket.close(code=1011)
