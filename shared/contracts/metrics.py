"""
Metrics Contracts

Pydantic models for building metrics collected at each EnergyPlus timestep.
Shared between: Simulation Service, Agent Service, Analytics Service.
"""

from __future__ import annotations

import uuid
from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class HVACMode(str, Enum):
    """HVAC operating mode."""

    COOLING = "COOLING"
    HEATING = "HEATING"
    FAN_ONLY = "FAN_ONLY"
    OFF = "OFF"
    ECONOMIZER = "ECONOMIZER"


class WeatherData(BaseModel):
    """Outdoor environmental conditions at the current timestep."""

    outdoor_temperature_c: float = Field(..., description="Outdoor dry-bulb temperature (°C)")
    outdoor_humidity_pct: float = Field(..., ge=0.0, le=100.0, description="Relative humidity (%)")
    solar_irradiance_wm2: float = Field(0.0, ge=0.0, description="Global horizontal irradiance (W/m²)")
    wind_speed_ms: float = Field(0.0, ge=0.0, description="Wind speed (m/s)")
    wind_direction_deg: float = Field(0.0, ge=0.0, le=360.0, description="Wind direction (degrees)")


class ZoneMetrics(BaseModel):
    """Per-zone building metrics at the current timestep."""

    zone_name: str = Field(..., description="EnergyPlus zone identifier")
    temperature_c: float = Field(..., description="Zone air temperature (°C)")
    thermostat_setpoint_c: float = Field(..., description="Active thermostat setpoint (°C)")
    pmv: float = Field(..., ge=-4.0, le=4.0, description="Predicted Mean Vote (-3 to +3)")
    ppd_pct: float = Field(..., ge=0.0, le=100.0, description="Predicted Percentage Dissatisfied (%)")
    occupancy_count: int = Field(0, ge=0, description="Number of occupants in zone")
    co2_ppm: float = Field(400.0, ge=0.0, description="CO₂ concentration (ppm)")
    relative_humidity_pct: float = Field(..., ge=0.0, le=100.0, description="Zone relative humidity (%)")
    hvac_mode: HVACMode = Field(HVACMode.OFF, description="Active HVAC mode for this zone")


class BuildingMetrics(BaseModel):
    """
    Complete building metrics snapshot at a single EnergyPlus timestep.

    This is the primary data payload published as a Redis Stream event
    (sim.metrics.timestep) and consumed by Agent and Analytics services.
    """

    # Identifiers
    simulation_id: uuid.UUID = Field(..., description="Parent simulation run ID")
    timestep: int = Field(..., ge=0, description="EnergyPlus timestep index")
    sim_time: datetime = Field(..., description="Simulation clock time at this timestep")

    # Per-zone metrics
    zones: dict[str, ZoneMetrics] = Field(
        default_factory=dict,
        description="Zone name → ZoneMetrics mapping",
    )

    # Building-wide power
    hvac_power_w: float = Field(0.0, ge=0.0, description="Total HVAC power draw (Watts)")
    lighting_power_w: float = Field(0.0, ge=0.0, description="Total lighting power (Watts)")
    equipment_power_w: float = Field(0.0, ge=0.0, description="Total plug load power (Watts)")
    total_power_w: float = Field(0.0, ge=0.0, description="Total building power (Watts)")

    # Cumulative energy
    cumulative_energy_kwh: float = Field(0.0, ge=0.0, description="Total energy this run (kWh)")
    baseline_energy_kwh: Optional[float] = Field(
        None, description="Baseline energy for same timestep (kWh) — populated by Analytics"
    )

    # Weather at this timestep
    weather: WeatherData = Field(..., description="Outdoor conditions")

    # Convenience aggregates
    avg_zone_temperature_c: Optional[float] = Field(
        None, description="Occupancy-weighted average zone temperature"
    )
    avg_pmv: Optional[float] = Field(None, description="Building-wide average PMV")
    total_occupancy: Optional[int] = Field(None, description="Total occupants across all zones")
