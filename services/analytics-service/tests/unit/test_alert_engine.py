"""Unit tests for AlertEngine."""

import uuid
from datetime import datetime

from shared.contracts.metrics import BuildingMetrics, WeatherData, ZoneMetrics
from src.engine.alert_engine import AlertEngine, AlertSeverity


def test_alert_engine_critical_power():
    """Verify AlertEngine generates critical alerts when power exceeds threshold."""
    engine = AlertEngine(power_critical_kw=15.0)

    weather = WeatherData(outdoor_temperature_c=22.0, outdoor_humidity_pct=50.0)
    zone = ZoneMetrics(zone_name="Thermal Zone 1", temperature_c=22.5, thermostat_setpoint_c=24.0, pmv=0.0, ppd_pct=5.0)
    metrics = BuildingMetrics(
        simulation_id=uuid.uuid4(),
        timestep=1,
        sim_time=datetime(2026, 7, 25, 12, 0, 0),
        zones={"Thermal Zone 1": zone},
        hvac_power_w=18000.0,
        total_power_w=20000.0,  # 20.0 kW > 15.0 kW threshold
        cumulative_energy_kwh=10.0,
        weather=weather,
    )

    alerts = engine.check_alerts(metrics)
    assert len(alerts) == 1
    assert alerts[0].severity == AlertSeverity.CRITICAL
    assert alerts[0].category == "HIGH_POWER_DEMAND"
