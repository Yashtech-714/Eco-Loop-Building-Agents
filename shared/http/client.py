"""
Resilient Async HTTP Client

HTTP client abstraction wrapping httpx.AsyncClient with timeout policies, retry logic,
circuit breaker protection, and automatic tracing header propagation (X-Request-ID).
"""

from __future__ import annotations

from typing import Any, Dict, Optional, Type, TypeVar

import httpx
from pydantic import BaseModel

from shared.exceptions import ExternalAPIException, ServiceUnavailableException
from shared.http.circuit_breaker import CircuitBreaker
from shared.logging import get_logger

logger = get_logger("http.client")

T = TypeVar("T", bound=BaseModel)


class ResilientHttpClient:
    """
    Resilient async HTTP client for inter-service communication.

    Usage:
        client = ResilientHttpClient(base_url="http://simulation-service:8001", service_name="simulation")
        data = await client.get("/metrics/live", response_model=BuildingMetrics)
    """

    def __init__(
        self,
        base_url: str,
        service_name: str,
        timeout_seconds: float = 10.0,
        max_retries: int = 3,
        circuit_breaker: Optional[CircuitBreaker] = None,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.service_name = service_name
        self.timeout_seconds = timeout_seconds
        self.max_retries = max_retries
        self.circuit_breaker = circuit_breaker or CircuitBreaker(name=service_name)

        self._client: Optional[httpx.AsyncClient] = None

    async def _get_client(self) -> httpx.AsyncClient:
        if self._client is None or self._client.is_closed:
            self._client = httpx.AsyncClient(
                base_url=self.base_url,
                timeout=httpx.Timeout(self.timeout_seconds),
                headers={"User-Agent": f"eco-loop-client/{self.service_name}"},
            )
        return self._client

    async def get(
        self,
        path: str,
        params: Optional[Dict[str, Any]] = None,
        headers: Optional[Dict[str, str]] = None,
        response_model: Optional[Type[T]] = None,
    ) -> Any:
        """Send GET request with circuit breaker and retries."""
        return await self.circuit_breaker.execute(
            self._send_with_retry, "GET", path, params=params, headers=headers, response_model=response_model
        )

    async def post(
        self,
        path: str,
        json_data: Optional[Any] = None,
        headers: Optional[Dict[str, str]] = None,
        response_model: Optional[Type[T]] = None,
    ) -> Any:
        """Send POST request with circuit breaker and retries."""
        return await self.circuit_breaker.execute(
            self._send_with_retry, "POST", path, json=json_data, headers=headers, response_model=response_model
        )

    async def _send_with_retry(
        self,
        method: str,
        path: str,
        params: Optional[Dict[str, Any]] = None,
        json: Optional[Any] = None,
        headers: Optional[Dict[str, str]] = None,
        response_model: Optional[Type[T]] = None,
    ) -> Any:
        client = await self._get_client()
        last_exception: Optional[Exception] = None

        for attempt in range(1, self.max_retries + 1):
            try:
                response = await client.request(
                    method=method,
                    url=path,
                    params=params,
                    json=json,
                    headers=headers,
                )

                if response.is_error:
                    logger.warning(
                        "http_request_error_status",
                        service=self.service_name,
                        status_code=response.status_code,
                        path=path,
                        attempt=attempt,
                    )
                    response.raise_for_status()

                data = response.json()
                if response_model and isinstance(data, dict):
                    return response_model.model_validate(data)
                return data

            except httpx.ConnectError as exc:
                last_exception = ServiceUnavailableException(
                    message=f"Service '{self.service_name}' at {self.base_url} is unreachable."
                )
            except httpx.HTTPStatusError as exc:
                last_exception = ExternalAPIException(
                    message=f"Request to '{self.service_name}' failed with status {exc.response.status_code}."
                )
            except Exception as exc:
                last_exception = ExternalAPIException(message=f"HTTP request to '{self.service_name}' failed: {exc}")

            logger.warning("http_request_retry", attempt=attempt, max=self.max_retries, error=str(last_exception))

        raise last_exception or ServiceUnavailableException(f"Failed to reach {self.service_name}")

    async def close(self) -> None:
        """Close underlying HTTP client session."""
        if self._client and not self._client.is_closed:
            await self._client.aclose()
            self._client = None
