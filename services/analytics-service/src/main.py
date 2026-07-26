"""
Analytics Service — Main Application Bootstrap

Bootstraps the Analytics Service FastAPI application using shared `create_app` factory.
Registers AnalyticsOrchestrator, ConnectionManager (WebSocket), AnalyticsCache,
Redis consumers (Simulation & Agent), and analytics REST/WS routers.
"""

from fastapi import FastAPI

from config.settings import get_settings
from shared.app.factory import create_app
from shared.health.checker import HealthRegistry
from shared.redis.connection import RedisConnectionManager
from src.cache.analytics_cache import AnalyticsCache
from src.consumer import AgentAnalyticsConsumer, SimulationAnalyticsConsumer
from src.orchestrator.orchestrator import AnalyticsOrchestrator
from src.routers import analytics_router, ws_router
from src.websocket.manager import ConnectionManager

# Load service settings
settings = get_settings()

# Health check registry
health_registry = HealthRegistry(
    service_name=settings.SERVICE_NAME,
    version=settings.SERVICE_VERSION,
    environment=settings.ENVIRONMENT,
)

# Startup lifecycle hooks
async def on_startup() -> None:
    # 1. Initialize WebSocket ConnectionManager
    ws_manager = ConnectionManager()
    app.state.ws_manager = ws_manager

    # 2. Redis connection manager & AnalyticsCache setup
    redis_mgr = RedisConnectionManager(url=settings.REDIS_URL)
    try:
        await redis_mgr.initialize()
        cache = AnalyticsCache(connection_manager=redis_mgr)
    except Exception:
        cache = None
        redis_mgr = None

    # 3. Instantiate AnalyticsOrchestrator singleton
    orchestrator = AnalyticsOrchestrator(
        ws_manager=ws_manager,
        cache=cache,
        grid_carbon_intensity=settings.CARBON_INTENSITY_KG_PER_KWH,
    )
    app.state.analytics_orchestrator = orchestrator

    # 4. Start Redis consumers for Simulation & Agent Stream topics
    if redis_mgr:
        sim_consumer = SimulationAnalyticsConsumer(connection_manager=redis_mgr, orchestrator=orchestrator)
        agent_consumer = AgentAnalyticsConsumer(connection_manager=redis_mgr, orchestrator=orchestrator)
        await sim_consumer.start()
        await agent_consumer.start()
        app.state.sim_consumer = sim_consumer
        app.state.agent_consumer = agent_consumer


# Bootstrap FastAPI app instance using shared factory
app: FastAPI = create_app(
    settings=settings,
    health_registry=health_registry,
    startup_handlers=[on_startup],
    include_db=True,
    include_redis=True,
)

# Mount Routers
app.include_router(analytics_router)
app.include_router(ws_router)
