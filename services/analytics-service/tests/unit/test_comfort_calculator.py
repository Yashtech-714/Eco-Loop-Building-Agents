"""Unit tests for ComfortAnalyzer."""

import uuid
from datetime import datetime

from shared.contracts.metrics import BuildingMetrics, WeatherData, ZoneMetrics
from src.engine.comfort_calculator import ComfortAnalyzer


def test_comfort_analyzer_compliance():
    """Verify ComfortAnalyzer evaluates ASHRAE Standard 55 compliance."""
    analyzer = ComfortAnalyzer()

    weather = WeatherData(outdoor_temperature_c=22.0, outdoor_humidity_pct=50.0)
    zone = ZoneMetrics(zone_name="Thermal Zone 1", temperature_c=22.5, thermostat_setpoint_c=24.0, pmv=0.2, ppd_pct=5.0)
    metrics = BuildingMetrics(
        simulation_id=uuid.uuid4(),
        timestep=1,
        sim_time=datetime(2026, 7, 25, 12, 0, 0),
        zones={"Thermal Zone 1": zone},
        hvac_power_w=15000.0,
        total_power_w=20000.0,
        cumulative_energy_kwh=10.0,
        weather=weather,
    )

    res = analyzer.analyze_comfort(metrics)
    assert res.avg_pmv == 0.2
    assert res.is_ashrae_compliant is True
    assert res.thermal_violations_count == 0
    assert res.comfort_pct == 100.0
