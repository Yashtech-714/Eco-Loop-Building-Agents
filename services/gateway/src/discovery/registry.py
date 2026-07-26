"""
Service Registry & Discovery Module

Maintains static upstream microservice addresses and health tracking.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Optional

from shared.logging import get_logger

logger = get_logger("gateway.discovery")


@dataclass
class ServiceEndpoint:
    """Service endpoint configuration."""

    name: str
    url: str
    is_healthy: bool = True


class ServiceRegistry:
    """Service discovery registry mapping upstream service names to URLs."""

    def __init__(self, initial_services: Optional[Dict[str, str]] = None) -> None:
        self._services: Dict[str, ServiceEndpoint] = {}
        if initial_services:
            for name, url in initial_services.items():
                self.register_service(name, url)

    def register_service(self, name: str, url: str) -> None:
        """Register upstream microservice."""
        self._services[name] = ServiceEndpoint(name=name, url=url, is_healthy=True)
        logger.info("service_registered", service=name, url=url)

    def get_service_url(self, name: str) -> Optional[str]:
        """Get base URL for registered service."""
        ep = self._services.get(name)
        return ep.url if ep else None

    def set_health(self, name: str, is_healthy: bool) -> None:
        """Update service health state."""
        if name in self._services:
            self._services[name].is_healthy = is_healthy

    def get_all_services(self) -> Dict[str, ServiceEndpoint]:
        """Return dict of all registered service endpoints."""
        return dict(self._services)
