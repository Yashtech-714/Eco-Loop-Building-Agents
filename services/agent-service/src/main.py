"""
Agent Service — Main Application Bootstrap

Bootstraps the Agent Service FastAPI application using shared `create_app` factory.
Registers AgentOrchestrator, OllamaClient, ResilientHttpClient (Simulation Service),
AgentConsumer, AgentPublisher, and agent REST routers.
"""

from fastapi import FastAPI

from config.settings import get_settings
from shared.app.factory import create_app
from shared.health.checker import HealthRegistry
from shared.http.client import ResilientHttpClient
from shared.redis.connection import RedisConnectionManager
from src.consumer.consumer import AgentConsumer
from src.llm.client import OllamaClient
from src.orchestrator.orchestrator import AgentOrchestrator
from src.publisher.publisher import AgentPublisher
from src.routers import agent_router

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
    # 1. Initialize Ollama LLM client
    ollama_client = OllamaClient(
        base_url=settings.OLLAMA_BASE_URL,
        model=settings.LLM_MODEL,
        temperature=settings.LLM_TEMPERATURE,
        timeout_seconds=settings.LLM_REQUEST_TIMEOUT,
    )

    # 2. Resilient HTTP client for Simulation Service REST API calls
    sim_client = ResilientHttpClient(
        base_url=settings.SIMULATION_SERVICE_URL,
        service_name="simulation-service",
    )

    # 3. Redis event publisher & consumer setup
    redis_mgr = RedisConnectionManager(url=settings.REDIS_URL)
    try:
        await redis_mgr.initialize()
        publisher = AgentPublisher(redis_mgr)
    except Exception:
        publisher = None
        redis_mgr = None

    # 4. Instantiate AgentOrchestrator singleton
    orchestrator = AgentOrchestrator(
        ollama_client=ollama_client,
        sim_client=sim_client,
        publisher=publisher,
    )
    app.state.agent_orchestrator = orchestrator

    # 5. Start Redis consumer for sim.metrics.timestep stream
    if redis_mgr:
        consumer = AgentConsumer(connection_manager=redis_mgr, orchestrator=orchestrator)
        await consumer.start()
        app.state.agent_consumer = consumer


# Bootstrap FastAPI app instance using shared factory
app: FastAPI = create_app(
    settings=settings,
    health_registry=health_registry,
    startup_handlers=[on_startup],
    include_db=True,
    include_redis=True,
)

# Mount Routers
app.include_router(agent_router)
