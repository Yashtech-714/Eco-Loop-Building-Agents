"""
Singleton Configuration Provider

Thread-safe configuration provider pattern for loading and caching service settings.
"""

from __future__ import annotations

import threading
from typing import Generic, Optional, TypeVar

from shared.config.base_settings import BaseServiceSettings
from shared.interfaces.base import ConfigurationProvider

T = TypeVar("T", bound=BaseServiceSettings)


class DefaultConfigurationProvider(ConfigurationProvider[T], Generic[T]):
    """
    Singleton thread-safe configuration provider for Pydantic Settings.

    Usage:
        provider = DefaultConfigurationProvider(MyServiceSettings)
        settings = provider.get_config()
    """

    def __init__(self, settings_cls: type[T]) -> None:
        self._settings_cls = settings_cls
        self._instance: Optional[T] = None
        self._lock = threading.Lock()

    def get_config(self) -> T:
        if self._instance is None:
            with self._lock:
                if self._instance is None:
                    self._instance = self._settings_cls()
        return self._instance

    def reload(self) -> T:
        """Force reload configuration from environment."""
        with self._lock:
            self._instance = self._settings_cls()
            return self._instance
