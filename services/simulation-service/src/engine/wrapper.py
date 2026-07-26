"""
pyenergyplus API Wrapper

Strongly typed, safe wrapper around EnergyPlus C/Python API (pyenergyplus).
Encapsulates raw handle lookup, variable registration, actuator setup, sensor querying,
and handle caching so no raw pyenergyplus calls occur outside this module.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import Any, Callable, Dict, Optional, Tuple

from shared.exceptions import EnergyPlusError
from shared.logging import get_logger

logger = get_logger("simulation.wrapper")


@dataclass
class VariableHandle:
    """Cached handle metadata for an EnergyPlus output variable."""

    variable_name: str
    variable_key: str
    handle: int


@dataclass
class ActuatorHandle:
    """Cached handle metadata for an EnergyPlus actuator."""

    component_type: str
    control_type: str
    actuator_key: str
    handle: int


class PyEnergyPlusWrapper:
    """
    Type-safe adapter wrapper around pyenergyplus API.

    Supports mock/fallback execution mode when running in environments without
    compiled EnergyPlus C-libraries installed (e.g. unit testing or dev containers).
    """

    def __init__(self, state_handle: Optional[Any] = None) -> None:
        self._state_handle = state_handle
        self._api: Optional[Any] = None
        self._variable_cache: Dict[Tuple[str, str], int] = {}
        self._actuator_cache: Dict[Tuple[str, str, str], int] = {}
        self._mock_mode = False

        self._init_api()

    def _init_api(self) -> None:
        """Attempt to load pyenergyplus API bindings."""
        try:
            from pyenergyplus.api import EnergyPlusAPI  # type: ignore
            self._api = EnergyPlusAPI()
            logger.info("pyenergyplus_api_loaded_successfully")
        except ImportError:
            self._mock_mode = True
            logger.warning("pyenergyplus_not_found_running_in_mock_adapter_mode")

    @property
    def is_mock(self) -> bool:
        """Returns True if running in fallback mock mode without C-bindings."""
        return self._mock_mode

    # ---------------------------------------------------------------------------
    # Variable Handle & Output Reading
    # ---------------------------------------------------------------------------

    def get_variable_handle(self, variable_name: str, variable_key: str = "") -> int:
        """Look up and cache output variable handle."""
        cache_key = (variable_name.upper(), variable_key.upper())
        if cache_key in self._variable_cache:
            return self._variable_cache[cache_key]

        if self._mock_mode:
            handle = len(self._variable_cache) + 100
            self._variable_cache[cache_key] = handle
            return handle

        try:
            handle = self._api.exchange.get_variable_handle(
                self._state_handle, variable_name, variable_key
            )
            if handle < 0:
                logger.warning(
                    "energyplus_variable_handle_not_found",
                    variable=variable_name,
                    key=variable_key,
                )
            self._variable_cache[cache_key] = handle
            return handle
        except Exception as exc:
            raise EnergyPlusError(
                f"Error retrieving variable handle for '{variable_name}' [{variable_key}]: {exc}"
            ) from exc

    def read_variable_value(self, handle: int, default_value: float = 0.0) -> float:
        """Read current floating-point value from EnergyPlus variable handle."""
        if handle < 0:
            return default_value

        if self._mock_mode:
            return default_value

        try:
            val = self._api.exchange.get_variable_value(self._state_handle, handle)
            return float(val)
        except Exception as exc:
            logger.error("read_variable_value_failed", handle=handle, error=str(exc))
            return default_value

    def read_variable(self, variable_name: str, variable_key: str = "", default_value: float = 0.0) -> float:
        """Convenience method to retrieve handle and read variable value."""
        handle = self.get_variable_handle(variable_name, variable_key)
        return self.read_variable_value(handle, default_value)

    # ---------------------------------------------------------------------------
    # Actuator Handle & Setpoint Actuation
    # ---------------------------------------------------------------------------

    def get_actuator_handle(
        self, component_type: str, control_type: str, actuator_key: str
    ) -> int:
        """Look up and cache actuator handle."""
        cache_key = (component_type.upper(), control_type.upper(), actuator_key.upper())
        if cache_key in self._actuator_cache:
            return self._actuator_cache[cache_key]

        if self._mock_mode:
            handle = len(self._actuator_cache) + 200
            self._actuator_cache[cache_key] = handle
            return handle

        try:
            handle = self._api.exchange.get_actuator_handle(
                self._state_handle, component_type, control_type, actuator_key
            )
            if handle < 0:
                logger.warning(
                    "energyplus_actuator_handle_not_found",
                    type=component_type,
                    control=control_type,
                    key=actuator_key,
                )
            self._actuator_cache[cache_key] = handle
            return handle
        except Exception as exc:
            raise EnergyPlusError(
                f"Error retrieving actuator handle for '{component_type}:{control_type}' [{actuator_key}]: {exc}"
            ) from exc

    def set_actuator_value(self, handle: int, value: float) -> bool:
        """Write floating-point setpoint value to EnergyPlus actuator handle."""
        if handle < 0:
            return False

        if self._mock_mode:
            return True

        try:
            self._api.exchange.set_actuator_value(self._state_handle, handle, value)
            return True
        except Exception as exc:
            logger.error("set_actuator_value_failed", handle=handle, value=value, error=str(exc))
            return False

    def actuate(self, component_type: str, control_type: str, actuator_key: str, value: float) -> bool:
        """Convenience method to retrieve actuator handle and set value."""
        handle = self.get_actuator_handle(component_type, control_type, actuator_key)
        return self.set_actuator_value(handle, value)

    # ---------------------------------------------------------------------------
    # Callbacks & Lifecycle Registration
    # ---------------------------------------------------------------------------

    def register_callback(self, point: str, callback_fn: Callable[[Any], None]) -> None:
        """Register timestep or event callback with EnergyPlus API."""
        if self._mock_mode:
            logger.debug("mock_mode_registered_callback", point=point)
            return

        try:
            if point == "callback_begin_system_timestep_before_predictor":
                self._api.runtime.callback_begin_system_timestep_before_predictor(
                    self._state_handle, callback_fn
                )
            elif point == "callback_after_predictor_after_hvac_managers":
                self._api.runtime.callback_after_predictor_after_hvac_managers(
                    self._state_handle, callback_fn
                )
            elif point == "callback_end_zone_timestep_after_zone_reporting":
                self._api.runtime.callback_end_zone_timestep_after_zone_reporting(
                    self._state_handle, callback_fn
                )
            else:
                logger.warning("unknown_callback_point", point=point)
        except Exception as exc:
            raise EnergyPlusError(f"Failed to register callback '{point}': {exc}") from exc

    def clear_cache(self) -> None:
        """Flush handle caches upon simulation restart."""
        self._variable_cache.clear()
        self._actuator_cache.clear()
