"""Unit tests for MetricsCollector."""

import uuid
from datetime import datetime

from shared.contracts.metrics import BuildingMetrics
from src.collector.metrics import MetricsCollector
from src.engine.wrapper import PyEnergyPlusWrapper


def test_metrics_collection():
    """Verify MetricsCollector converts raw variables into validated BuildingMetrics objects."""
    wrapper = PyEnergyPlusWrapper()
    collector = MetricsCollector(wrapper=wrapper, zone_names=["Thermal Zone 1"])

    sim_id = uuid.uuid4()
    now = datetime.utcnow()

    metrics = collector.collect_timestep_metrics(simulation_id=sim_id, timestep=0, sim_time=now)

    assert isinstance(metrics, BuildingMetrics)
    assert metrics.simulation_id == sim_id
    assert metrics.timestep == 0
    assert "Thermal Zone 1" in metrics.zones
    assert metrics.zones["Thermal Zone 1"].temperature_c == 22.5
    assert metrics.weather.outdoor_temperature_c == 22.0
    assert metrics.cumulative_energy_kwh >= 0.0
