"""Unit tests for KPIEngine."""

import uuid
from datetime import datetime

from shared.contracts.metrics import BuildingMetrics, WeatherData, ZoneMetrics
from src.engine.kpi_engine import KPIEngine


def test_kpi_engine_calculation():
    """Verify KPIEngine computes total kWh, peak kW demand, load factor, and intensity."""
    engine = KPIEngine(building_area_m2=1000.0)

    weather = WeatherData(outdoor_temperature_c=22.0, outdoor_humidity_pct=50.0)
    zone = ZoneMetrics(zone_name="Thermal Zone 1", temperature_c=22.5, thermostat_setpoint_c=24.0, pmv=0.0, ppd_pct=5.0)
    metrics = BuildingMetrics(
        simulation_id=uuid.uuid4(),
        timestep=1,
        sim_time=datetime(2026, 7, 25, 12, 0, 0),
        zones={"Thermal Zone 1": zone},
        hvac_power_w=15000.0,
        lighting_power_w=5000.0,
        total_power_w=20000.0,
        cumulative_energy_kwh=10.0,
        weather=weather,
    )

    kpis = engine.calculate_kpis(metrics)
    assert kpis.total_energy_kwh == 10.0
    assert kpis.current_power_kw == 20.0
    assert kpis.peak_demand_kw == 20.0
    assert kpis.load_factor == 1.0
    assert kpis.energy_intensity_kwh_m2 == 0.01
    assert kpis.hvac_energy_pct == 75.0
