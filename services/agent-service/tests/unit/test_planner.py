"""Unit tests for Planner."""

import uuid
from datetime import datetime

from shared.contracts.agent import AgentObjective
from shared.contracts.metrics import BuildingMetrics, WeatherData, ZoneMetrics
from src.planner.planner import Planner


def test_planner_objective_prioritization():
    """Verify Planner prioritizes objectives based on time-of-day and comfort bounds."""
    planner = Planner()

    weather = WeatherData(
        outdoor_temperature_c=22.0,
        outdoor_humidity_pct=50.0,
        solar_irradiance_wm2=0.0,
        wind_speed_ms=1.5,
    )
    zone = ZoneMetrics(
        zone_name="Thermal Zone 1",
        temperature_c=22.5,
        thermostat_setpoint_c=24.0,
        pmv=0.0,
        ppd_pct=5.0,
        occupancy_count=5,
        relative_humidity_pct=50.0,
    )
    metrics = BuildingMetrics(
        simulation_id=uuid.uuid4(),
        timestep=1,
        sim_time=datetime(2026, 7, 25, 12, 0, 0),
        zones={"Thermal Zone 1": zone},
        hvac_power_w=15000.0,
        lighting_power_w=5000.0,
        equipment_power_w=0.0,
        total_power_w=20000.0,
        cumulative_energy_kwh=5.0,
        weather=weather,
        avg_zone_temperature_c=22.5,
        avg_pmv=0.0,
        total_occupancy=5,
    )

    objectives = planner.prioritize_objectives(metrics)
    assert len(objectives) > 0
    assert AgentObjective.MAINTAIN_COMFORT in objectives
    assert AgentObjective.MINIMIZE_ENERGY in objectives
