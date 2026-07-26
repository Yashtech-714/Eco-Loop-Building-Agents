"""
Redis-Backed Rate Limiter

Implements fixed-window rate limiting per-IP or per-user using Redis.
Returns HTTP 429 Too Many Requests with Retry-After header if threshold breached.
"""

from __future__ import annotations

import time
from typing import Optional

from fastapi import Request, Response
from fastapi.responses import JSONResponse

from shared.logging import get_logger
from shared.redis.connection import RedisConnectionManager

logger = get_logger("gateway.rate_limiter")


class RedisRateLimiter:
    """Redis-backed rate limiter enforcing request rate caps."""

    def __init__(
        self,
        connection_manager: Optional[RedisConnectionManager] = None,
        requests_per_minute: int = 100,
    ) -> None:
        self.connection_manager = connection_manager
        self.requests_per_minute = requests_per_minute

    async def check_rate_limit(self, request: Request, key_prefix: str = "rate_limit") -> Optional[Response]:
        """
        Evaluate rate limit for incoming request.
        Returns None if allowed, or JSONResponse(status_code=429) if rate limit exceeded.
        """
        if not self.connection_manager:
            return None

        client_ip = request.client.host if request.client else "127.0.0.1"
        user_id = getattr(request.state, "user_id", client_ip)
        current_minute = int(time.time() / 60)
        cache_key = f"{key_prefix}:{user_id}:{current_minute}"

        try:
            redis_client = await self.connection_manager.get_client()
            current_count = await redis_client.incr(cache_key)
            if current_count == 1:
                await redis_client.expire(cache_key, 60)

            if current_count > self.requests_per_minute:
                logger.warning(
                    "rate_limit_exceeded",
                    user_id=user_id,
                    count=current_count,
                    limit=self.requests_per_minute,
                )
                headers = {"Retry-After": "60", "X-RateLimit-Limit": str(self.requests_per_minute)}
                return JSONResponse(
                    status_code=429,
                    content={
                        "success": False,
                        "error_code": "RATE_LIMIT_EXCEEDED",
                        "message": f"Rate limit exceeded. Maximum {self.requests_per_minute} requests per minute allowed.",
                    },
                    headers=headers,
                )
        except Exception as exc:
            logger.warning("rate_limit_redis_error_allowing_request", error=str(exc))

        return None
