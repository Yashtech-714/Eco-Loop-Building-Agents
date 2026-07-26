"""Stateless unit conversion utilities."""

from __future__ import annotations


def celsius_to_fahrenheit(celsius: float) -> float:
    """Convert Celsius to Fahrenheit."""
    return (celsius * 9 / 5) + 32


def fahrenheit_to_celsius(fahrenheit: float) -> float:
    """Convert Fahrenheit to Celsius."""
    return (fahrenheit - 32) * 5 / 9


def watts_to_kilowatts(watts: float) -> float:
    """Convert Watts to Kilowatts."""
    return watts / 1000.0


def kilowatts_to_watts(kilowatts: float) -> float:
    """Convert Kilowatts to Watts."""
    return kilowatts * 1000.0


def kwh_to_joules(kwh: float) -> float:
    """Convert kilowatt-hours to Joules."""
    return kwh * 3_600_000.0


def joules_to_kwh(joules: float) -> float:
    """Convert Joules to kilowatt-hours."""
    return joules / 3_600_000.0


def kwh_to_mwh(kwh: float) -> float:
    """Convert kilowatt-hours to megawatt-hours."""
    return kwh / 1000.0


def ppm_to_percent(ppm: float) -> float:
    """Convert parts per million to percentage."""
    return ppm / 10_000.0


def kg_co2_to_tonnes(kg: float) -> float:
    """Convert kilograms of CO₂ to metric tonnes."""
    return kg / 1000.0
