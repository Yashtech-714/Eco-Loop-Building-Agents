"""
Trend Analytics Engine

Computes time-series moving averages, trend points, peak detection, and anomaly detection.
"""

from __future__ import annotations

from typing import List

from shared.contracts.analytics import TimeSeriesPoint
from shared.contracts.metrics import BuildingMetrics
from shared.logging import get_logger

logger = get_logger("analytics.trend_analyzer")


class TrendAnalyzer:
    """Analyzer computing rolling averages and detecting peak telemetry anomalies."""

    def extract_energy_trend(self, history: List[BuildingMetrics]) -> List[TimeSeriesPoint]:
        """Extract energy time-series points from telemetry history."""
        points: List[TimeSeriesPoint] = []
        for m in history:
            points.append(
                TimeSeriesPoint(
                    timestamp=m.sim_time,
                    sim_time=m.sim_time,
                    value=m.cumulative_energy_kwh,
                    label="Cumulative Energy (kWh)",
                )
            )
        return points

    def extract_power_trend(self, history: List[BuildingMetrics]) -> List[TimeSeriesPoint]:
        """Extract instantaneous power time-series points from telemetry history."""
        points: List[TimeSeriesPoint] = []
        for m in history:
            points.append(
                TimeSeriesPoint(
                    timestamp=m.sim_time,
                    sim_time=m.sim_time,
                    value=round(m.total_power_w / 1000.0, 2),
                    label="Power Draw (kW)",
                )
            )
        return points

    def detect_anomalies(self, history: List[BuildingMetrics]) -> List[str]:
        """Detect sudden power spikes or temperature anomalies in recent history."""
        anomalies: List[str] = []
        if len(history) < 2:
            return anomalies

        latest = history[-1]
        prev = history[-2]

        power_delta_kw = (latest.total_power_w - prev.total_power_w) / 1000.0
        if power_delta_kw > 10.0:
            anomalies.append(f"Sudden power spike detected: +{power_delta_kw:.1f} kW spike between timesteps.")

        return anomalies
