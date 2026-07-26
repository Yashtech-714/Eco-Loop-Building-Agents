"""Agent Service settings."""

from __future__ import annotations

from functools import lru_cache

from shared.config.base_settings import BaseServiceSettings


class AgentSettings(BaseServiceSettings):
    """Agent Service configuration."""

    SERVICE_NAME: str = "agent-service"
    PORT: int = 8002

    # LLM configuration
    OLLAMA_BASE_URL: str = "http://ollama:11434"
    LLM_MODEL: str = "qwen2.5:7b"
    LLM_TEMPERATURE: float = 0.1
    LLM_MAX_TOKENS: int = 1024
    LLM_REQUEST_TIMEOUT: float = 60.0
    LLM_MAX_RETRIES: int = 3

    # Agent behavior
    CONTROL_LOOP_INTERVAL_SECONDS: int = 30
    AGENT_MEMORY_WINDOW: int = 10          # Short-term memory size
    AGENT_MAX_TOOL_CALLS: int = 5          # Max tools per decision cycle
    AGENT_CONFIDENCE_THRESHOLD: float = 0.4  # Min confidence to actuate

    # Downstream services
    SIMULATION_SERVICE_URL: str = "http://simulation-service:8001"
    SIMULATION_CLIENT_TIMEOUT: float = 10.0
    CIRCUIT_BREAKER_FAILURE_THRESHOLD: int = 3
    CIRCUIT_BREAKER_RECOVERY_SECONDS: int = 30

    # Agent database
    AGENT_DB_URL: str = "postgresql+asyncpg://eco_agent:password@postgres-agent:5432/eco_agent"
    AGENT_DB_POOL_SIZE: int = 10
    AGENT_DB_MAX_OVERFLOW: int = 20


@lru_cache(maxsize=1)
def get_settings() -> AgentSettings:
    return AgentSettings()
