"""Routers package."""

from .aggregation_routes import router as aggregation_router
from .auth_routes import router as auth_router
from .proxy_routes import router as proxy_router
from .ws_proxy import router as ws_proxy_router

__all__ = [
    "auth_router",
    "aggregation_router",
    "proxy_router",
    "ws_proxy_router",
]
