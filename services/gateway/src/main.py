"""
API Gateway — Main Application Bootstrap

Bootstraps the API Gateway FastAPI application using shared `create_app` factory.
Registers JWTAuthManager, ServiceRegistry, GatewayOrchestrator, RedisRateLimiter,
and mounts authentication, aggregation, proxy, and WebSocket routers.
"""

from fastapi import FastAPI

from config.settings import get_settings
from shared.app.factory import create_app
from shared.health.checker import BaseHealthChecker, HealthRegistry
from shared.http.client import ResilientHttpClient
from shared.redis.connection import RedisConnectionManager
from src.auth.jwt import JWTAuthManager
from src.clients.agent import AgentClient
from src.clients.analytics import AnalyticsClient
from src.clients.simulation import SimulationClient
from src.discovery.registry import ServiceRegistry
from src.orchestrator.orchestrator import GatewayOrchestrator
from src.rate_limiter.limiter import RedisRateLimiter
from src.routers import aggregation_router, auth_router, proxy_router, ws_proxy_router

# Load gateway settings
settings = get_settings()

# Health check registry
health_registry = HealthRegistry(
    service_name=settings.SERVICE_NAME,
    version=settings.SERVICE_VERSION,
    environment=settings.ENVIRONMENT,
)

# Startup lifecycle hooks
async def on_startup() -> None:
    # 1. Initialize JWT Authentication Manager
    auth_manager = JWTAuthManager(
        secret_key=settings.JWT_SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM,
    )
    app.state.auth_manager = auth_manager

    # 2. Service Discovery Registry
    registry = ServiceRegistry({
        "simulation": settings.SIMULATION_SERVICE_URL,
        "agent": settings.AGENT_SERVICE_URL,
        "analytics": settings.ANALYTICS_SERVICE_URL,
    })
    app.state.registry = registry

    # 3. Downstream HTTP Clients
    sim_http = ResilientHttpClient(base_url=settings.SIMULATION_SERVICE_URL, service_name="simulation-service")
    agent_http = ResilientHttpClient(base_url=settings.AGENT_SERVICE_URL, service_name="agent-service")
    analytics_http = ResilientHttpClient(base_url=settings.ANALYTICS_SERVICE_URL, service_name="analytics-service")

    sim_client = SimulationClient(sim_http)
    agent_client = AgentClient(agent_http)
    analytics_client = AnalyticsClient(analytics_http)

    # 4. Gateway Orchestrator
    orchestrator = GatewayOrchestrator(
        auth_manager=auth_manager,
        registry=registry,
        sim_client=sim_client,
        agent_client=agent_client,
        analytics_client=analytics_client,
    )
    app.state.gateway_orchestrator = orchestrator

    # 5. Redis Rate Limiter
    try:
        redis_mgr = RedisConnectionManager(url=settings.REDIS_URL)
        await redis_mgr.initialize()
        limiter = RedisRateLimiter(
            connection_manager=redis_mgr,
            requests_per_minute=settings.RATE_LIMIT_REQUESTS_PER_MINUTE,
        )
        app.state.rate_limiter = limiter
    except Exception:
        app.state.rate_limiter = None


# Bootstrap FastAPI app instance using shared factory
app: FastAPI = create_app(
    settings=settings,
    health_registry=health_registry,
    startup_handlers=[on_startup],
    include_db=False,  # Gateway is stateless
    include_redis=True,
)

# Mount Routers
app.include_router(auth_router)
app.include_router(aggregation_router)
app.include_router(proxy_router)
app.include_router(ws_proxy_router)
