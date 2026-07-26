"""
Shared Utilities Package

Stateless utility functions with no business logic or dependencies
on any service-specific code.
"""

from .datetime_utils import format_sim_time, parse_sim_time, utcnow
from .id_generators import new_simulation_id, new_uuid
from .unit_conversions import celsius_to_fahrenheit, fahrenheit_to_celsius, watts_to_kilowatts, kwh_to_joules

__all__ = [
    "utcnow",
    "format_sim_time",
    "parse_sim_time",
    "new_uuid",
    "new_simulation_id",
    "celsius_to_fahrenheit",
    "fahrenheit_to_celsius",
    "watts_to_kilowatts",
    "kwh_to_joules",
]
