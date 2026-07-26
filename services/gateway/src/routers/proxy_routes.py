"""
Reverse Proxy Routes

Proxies REST requests to upstream microservices:
- /api/v1/sim/**       -> Simulation Service (http://simulation-service:8001)
- /api/v1/agent/**     -> Agent Service (http://agent-service:8002)
- /api/v1/analytics/** -> Analytics Service (http://analytics-service:8003)
"""

from typing import Any, Dict

import httpx
from fastapi import APIRouter, Depends, Request, Response

from shared.exceptions import ServiceUnavailableException
from shared.logging import get_logger
from src.auth.rbac import AuthenticatedUser, UserRole, require_role
from src.rate_limiter.limiter import RedisRateLimiter

logger = get_logger("gateway.proxy")

router = APIRouter(prefix="/api/v1", tags=["proxy"])


async def proxy_request(request: Request, upstream_base_url: str, path: str) -> Response:
    """Forward incoming request to target upstream microservice."""
    # Check rate limiter
    limiter: RedisRateLimiter = getattr(request.app.state, "rate_limiter", None)
    if limiter:
        rate_resp = await limiter.check_rate_limit(request)
        if rate_resp:
            return rate_resp

    target_url = f"{upstream_base_url.rstrip('/')}/{path.lstrip('/')}"
    headers = dict(request.headers)
    headers.pop("host", None)

    body = await request.body()

    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.request(
                method=request.method,
                url=target_url,
                headers=headers,
                params=dict(request.query_params),
                content=body,
            )
            return Response(
                content=resp.content,
                status_code=resp.status_code,
                headers=dict(resp.headers),
            )
    except Exception as exc:
        logger.error("proxy_request_failed", target_url=target_url, error=str(exc))
        raise ServiceUnavailableException(f"Upstream service at {upstream_base_url} is unreachable.") from exc


# Simulation Service Proxy Routes
@router.api_route("/sim/{path:path}", methods=["GET", "POST", "PUT", "DELETE"])
async def proxy_simulation(
    path: str,
    request: Request,
    user: AuthenticatedUser = Depends(require_role([UserRole.VIEWER, UserRole.OPERATOR, UserRole.ADMIN])),
) -> Response:
    """Proxy requests to Simulation Service."""
    url = request.app.state.settings.SIMULATION_SERVICE_URL
    return await proxy_request(request, url, path)


# Agent Service Proxy Routes
@router.api_route("/agent/{path:path}", methods=["GET", "POST", "PUT", "DELETE"])
async def proxy_agent(
    path: str,
    request: Request,
    user: AuthenticatedUser = Depends(require_role([UserRole.VIEWER, UserRole.OPERATOR, UserRole.ADMIN])),
) -> Response:
    """Proxy requests to Agent Service."""
    url = request.app.state.settings.AGENT_SERVICE_URL
    return await proxy_request(request, url, path)


# Analytics Service Proxy Routes
@router.api_route("/analytics/{path:path}", methods=["GET", "POST", "PUT", "DELETE"])
async def proxy_analytics(
    path: str,
    request: Request,
    user: AuthenticatedUser = Depends(require_role([UserRole.VIEWER, UserRole.OPERATOR, UserRole.ADMIN])),
) -> Response:
    """Proxy requests to Analytics Service."""
    url = request.app.state.settings.ANALYTICS_SERVICE_URL
    return await proxy_request(request, url, path)
