"""Unit tests for PyEnergyPlusWrapper."""

import pytest
from src.engine.wrapper import PyEnergyPlusWrapper


def test_wrapper_initialization():
    """Verify PyEnergyPlusWrapper initializes cleanly in mock mode when C-libs are absent."""
    wrapper = PyEnergyPlusWrapper()
    assert wrapper is not None
    assert isinstance(wrapper.is_mock, bool)


def test_variable_handle_lookup():
    """Verify variable handle retrieval and caching."""
    wrapper = PyEnergyPlusWrapper()
    handle1 = wrapper.get_variable_handle("Zone Mean Air Temperature", "Thermal Zone 1")
    handle2 = wrapper.get_variable_handle("Zone Mean Air Temperature", "Thermal Zone 1")

    assert isinstance(handle1, int)
    assert handle1 == handle2  # Must return cached handle


def test_read_variable_value():
    """Verify reading variable value with default fallback."""
    wrapper = PyEnergyPlusWrapper()
    val = wrapper.read_variable("Zone Mean Air Temperature", "Thermal Zone 1", default_value=22.5)
    assert isinstance(val, float)
    assert val == 22.5


def test_actuator_actuation():
    """Verify actuator lookup and setpoint actuation."""
    wrapper = PyEnergyPlusWrapper()
    handle = wrapper.get_actuator_handle("Zone Temperature Control", "Cooling Setpoint", "Thermal Zone 1")
    assert isinstance(handle, int)

    success = wrapper.set_actuator_value(handle, 24.0)
    assert success is True
