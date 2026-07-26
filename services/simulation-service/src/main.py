"""
Simulation Service — Main Application Bootstrap

Bootstraps the Simulation Service FastAPI application using shared `create_app` factory.
Registers simulation manager, routers, database manager, and Redis event publisher.
Includes auto-start and background timestep loop so telemetry flows immediately.
"""

import asyncio

from fastapi import FastAPI

from config.settings import get_settings
from shared.app.factory import create_app
from shared.contracts.simulation import SimulationConfig, SimulationMode, SimulationStatus
from shared.health.checker import HealthRegistry
from shared.redis.connection import RedisConnectionManager
from src.engine.manager import SimulationManager
from src.publisher.publisher import SimulationPublisher
from src.routers import lifecycle_router, metrics_router, runs_router, setpoints_router

# Load service settings
settings = get_settings()

# Health check registry
health_registry = HealthRegistry(
    service_name=settings.SERVICE_NAME,
    version=settings.SERVICE_VERSION,
    environment=settings.ENVIRONMENT,
)

# Background loop task reference
_timestep_task: asyncio.Task | None = None


async def _run_timestep_loop(manager: SimulationManager) -> None:
    """
    Background coroutine that advances the simulation by one timestep every
    TIMESTEP_INTERVAL_SECONDS. Runs forever while the simulation is RUNNING.
    When the simulation is stopped/paused it simply waits and polls again.
    """
    TIMESTEP_INTERVAL_SECONDS = 5.0  # advance one 15-min sim timestep every 5 real seconds

    while True:
        try:
            if manager.is_running and not manager.is_paused:
                await manager.advance_timestep()
        except Exception:
            pass  # Don't let exceptions kill the loop

        await asyncio.sleep(TIMESTEP_INTERVAL_SECONDS)


async def on_startup() -> None:
    global _timestep_task

    # 1. Redis connection manager
    redis_mgr = RedisConnectionManager(url=settings.REDIS_URL)
    try:
        await redis_mgr.initialize()
        publisher = SimulationPublisher(redis_mgr)
    except Exception:
        publisher = None

    # 2. Instantiate SimulationManager orchestrator singleton
    manager = SimulationManager(publisher=publisher, ring_buffer_capacity=settings.METRICS_RING_BUFFER_SIZE)
    app.state.simulation_manager = manager

    # 3. Auto-start simulation so dashboard has live data immediately
    try:
        config = SimulationConfig(
            idf_path="/app/idf/building.idf",
            epw_path="/app/idf/weather/climate.epw",
            mode=SimulationMode.AI_OPTIMIZED,
        )
        await manager.start_simulation(config)
    except Exception:
        pass  # Already running or other error — continue anyway

    # 4. Launch background timestep loop
    _timestep_task = asyncio.create_task(_run_timestep_loop(manager))


async def on_shutdown() -> None:
    global _timestep_task
    if _timestep_task:
        _timestep_task.cancel()


# Bootstrap FastAPI app instance using shared factory
app: FastAPI = create_app(
    settings=settings,
    health_registry=health_registry,
    startup_handlers=[on_startup],
    shutdown_handlers=[on_shutdown],
    include_db=True,
    include_redis=True,
)

# Mount Routers
app.include_router(lifecycle_router)
app.include_router(metrics_router)
app.include_router(setpoints_router)
app.include_router(runs_router)
