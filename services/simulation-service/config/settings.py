"""Simulation Service settings."""

from __future__ import annotations

from functools import lru_cache
from typing import Optional

from shared.config.base_settings import BaseServiceSettings


class SimulationSettings(BaseServiceSettings):
    """Simulation Service configuration."""

    SERVICE_NAME: str = "simulation-service"
    PORT: int = 8001

    # EnergyPlus configuration
    ENERGYPLUS_DIR: str = "/usr/local/EnergyPlus"
    ENERGYPLUS_IDF_PATH: str = "/app/idf/building.idf"
    ENERGYPLUS_BASELINE_IDF_PATH: str = "/app/idf/building_baseline.idf"
    ENERGYPLUS_EPW_PATH: str = "/app/idf/weather/climate.epw"
    ENERGYPLUS_TIMESTEPS_PER_HOUR: int = 4
    ENERGYPLUS_OUTPUT_DIR: str = "/app/ep_output"

    # Control loop
    CONTROL_LOOP_INTERVAL_SECONDS: int = 30

    # Simulation database
    SIMULATION_DB_URL: str = "postgresql+asyncpg://eco_sim:password@postgres-sim:5432/eco_simulation"
    SIMULATION_DB_POOL_SIZE: int = 10
    SIMULATION_DB_MAX_OVERFLOW: int = 20

    # State management
    METRICS_RING_BUFFER_SIZE: int = 100

    # Logging
    SIM_LOG_DIR: str = "/app/logs"


@lru_cache(maxsize=1)
def get_settings() -> SimulationSettings:
    return SimulationSettings()
