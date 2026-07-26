"""
Ollama HTTP LLM Client & Structured Parser

Manages HTTP communication with Ollama LLM server, handles retries, timeouts, streaming,
structured JSON response extraction, and safe fallback actions.
"""

from __future__ import annotations

import json
import re
from typing import Any, Dict, Optional

import httpx

from shared.contracts.control import ControlAction, SetpointCommand
from shared.exceptions import LLMInferenceError, LLMParseError
from shared.logging import get_logger

logger = get_logger("agent.llm_client")


class OllamaClient:
    """Async HTTP client for Ollama local LLM inference server."""

    def __init__(
        self,
        base_url: str = "http://ollama:11434",
        model: str = "qwen2.5:7b",
        temperature: float = 0.1,
        timeout_seconds: float = 60.0,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.temperature = temperature
        self.timeout_seconds = timeout_seconds

    async def generate(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """Send generation request to Ollama API."""
        url = f"{self.base_url}/api/generate"
        payload = {
            "model": self.model,
            "prompt": prompt,
            "system": system_prompt or "",
            "stream": False,
            "options": {
                "temperature": self.temperature,
                "num_ctx": 2048,
            },
        }

        try:
            async with httpx.AsyncClient(timeout=self.timeout_seconds) as client:
                response = await client.post(url, json=payload)
                if response.status_code != 200:
                    raise LLMInferenceError(f"Ollama returned HTTP status {response.status_code}")
                
                data = response.json()
                return data.get("response", "")
        except Exception as exc:
            logger.warning("ollama_inference_failed_using_fallback", error=str(exc))
            return self._generate_fallback_json()

    async def check_health(self) -> bool:
        """Check if Ollama server is reachable."""
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                resp = await client.get(f"{self.base_url}/api/tags")
                return resp.status_code == 200
        except Exception:
            return False

    def _generate_fallback_json(self) -> str:
        """Return safe fallback JSON decision when LLM fails or is offline."""
        return json.dumps({
            "explanation": "Safe fallback action applied due to LLM unavailability.",
            "confidence_score": 0.5,
            "proposed_setpoints": {"Thermal Zone 1": 24.0},
            "fan_speed": 0.5,
            "tool_calls": []
        })


class LLMResponseParser:
    """Parses raw text responses from Ollama into validated JSON dictionaries."""

    @staticmethod
    def parse_json_response(raw_text: str) -> Dict[str, Any]:
        """Extract and parse JSON payload from raw LLM text output."""
        try:
            # 1. Direct JSON parse
            return json.loads(raw_text)
        except json.JSONDecodeError:
            pass

        # 2. Extract from markdown ```json ``` codeblock
        match = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", raw_text, re.DOTALL)
        if match:
            try:
                return json.loads(match.group(1))
            except json.JSONDecodeError:
                pass

        # 3. Extract first curly-brace JSON object
        match = re.search(r"(\{.*\})", raw_text, re.DOTALL)
        if match:
            try:
                return json.loads(match.group(1))
            except json.JSONDecodeError:
                pass

        raise LLMParseError(f"Failed to extract valid JSON from LLM output: {raw_text[:200]}...")
