"""
KPI Calculation Engine

Computes energy consumption, instantaneous power, peak demand, average load factor,
and energy intensity (kWh/m²) from BuildingMetrics telemetry.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import List, Optional

from shared.contracts.metrics import BuildingMetrics
from shared.logging import get_logger
from shared.utils import utcnow

logger = get_logger("analytics.kpi_engine")


@dataclass
class EnergyKPIResult:
    """Calculated energy performance indicators."""

    total_energy_kwh: float
    current_power_kw: float
    peak_demand_kw: float
    avg_demand_kw: float
    load_factor: float
    energy_intensity_kwh_m2: float
    hvac_energy_pct: float
    lighting_energy_pct: float


class KPIEngine:
    """Engine computing building energy KPIs."""

    def __init__(self, building_area_m2: float = 1000.0) -> None:
        self.building_area_m2 = building_area_m2

    def calculate_kpis(self, metrics: BuildingMetrics, history: Optional[List[BuildingMetrics]] = None) -> EnergyKPIResult:
        """Compute energy KPIs for current timestep telemetry."""
        total_kwh = metrics.cumulative_energy_kwh
        current_kw = metrics.total_power_w / 1000.0

        history_list = history or [metrics]
        powers_kw = [m.total_power_w / 1000.0 for m in history_list]
        peak_kw = max(powers_kw) if powers_kw else current_kw
        avg_kw = sum(powers_kw) / len(powers_kw) if powers_kw else current_kw

        # Load Factor = Average Demand / Peak Demand
        load_factor = (avg_kw / peak_kw) if peak_kw > 0 else 1.0
        load_factor = min(1.0, max(0.0, load_factor))

        # Energy Intensity (kWh / m²)
        intensity = total_kwh / self.building_area_m2 if self.building_area_m2 > 0 else 0.0

        # Submeter breakdown percentages
        total_w = max(1.0, metrics.total_power_w)
        hvac_pct = (metrics.hvac_power_w / total_w) * 100.0
        lighting_pct = (metrics.lighting_power_w / total_w) * 100.0

        return EnergyKPIResult(
            total_energy_kwh=round(total_kwh, 3),
            current_power_kw=round(current_kw, 2),
            peak_demand_kw=round(peak_kw, 2),
            avg_demand_kw=round(avg_kw, 2),
            load_factor=round(load_factor, 2),
            energy_intensity_kwh_m2=round(intensity, 4),
            hvac_energy_pct=round(hvac_pct, 1),
            lighting_energy_pct=round(lighting_pct, 1),
        )
