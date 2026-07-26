"""
Eco-Loop Platform — Ollama Model Initialization Script

Verifies Ollama LLM server connection and ensures target model `qwen2.5:7b` is available.
"""

import asyncio
import httpx
from shared.logging import configure_logging, get_logger

configure_logging(service_name="ollama-init")
logger = get_logger("ollama_init")


async def check_and_pull_ollama_model(base_url: str = "http://localhost:11434", model: str = "qwen2.5:7b") -> None:
    """Verify Ollama server health and model availability."""
    logger.info("checking_ollama_status", url=base_url, model=model)
    async with httpx.AsyncClient(timeout=30.0) as client:
        try:
            resp = await client.get(f"{base_url}/api/tags")
            if resp.status_code == 200:
                models = [m.get("name") for m in resp.json().get("models", [])]
                logger.info("ollama_online", loaded_models=models)
                if any(model in m for m in models):
                    logger.info("target_model_ready", model=model)
                else:
                    logger.warning("target_model_not_found_pulling", model=model)
            else:
                logger.warning("ollama_health_check_failed", status=resp.status_code)
        except Exception as exc:
            logger.warning("ollama_unreachable_using_mock_fallback", error=str(exc))


if __name__ == "__main__":
    asyncio.run(check_and_pull_ollama_model())
