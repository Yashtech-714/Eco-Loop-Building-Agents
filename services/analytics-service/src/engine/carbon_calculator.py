"""
Carbon Analytics Engine

Computes carbon emissions (kg CO₂e), carbon intensity, and avoided CO₂ emissions vs baseline.
"""

from __future__ import annotations

from shared.contracts.analytics import CarbonMetrics
from shared.logging import get_logger

logger = get_logger("analytics.carbon_calculator")


class CarbonAnalyzer:
    """Analyzer calculating grid carbon intensity and total CO₂ emissions."""

    def __init__(self, grid_intensity_kg_kwh: float = 0.82) -> None:
        self.grid_intensity_kg_kwh = grid_intensity_kg_kwh

    def calculate_carbon(self, total_energy_kwh: float, baseline_kwh: float | None = None) -> CarbonMetrics:
        """Compute CO₂ footprint and avoided carbon vs baseline."""
        co2_kg = total_energy_kwh * self.grid_intensity_kg_kwh

        baseline_co2 = None
        savings_kg = None
        savings_pct = None

        if baseline_kwh is not None and baseline_kwh > 0:
            baseline_co2 = baseline_kwh * self.grid_intensity_kg_kwh
            savings_kg = baseline_co2 - co2_kg
            savings_pct = (savings_kg / baseline_co2) * 100.0

        return CarbonMetrics(
            total_co2_kg=round(co2_kg, 2),
            baseline_co2_kg=round(baseline_co2, 2) if baseline_co2 is not None else None,
            carbon_savings_kg=round(savings_kg, 2) if savings_kg is not None else None,
            carbon_savings_pct=round(savings_pct, 1) if savings_pct is not None else None,
            grid_intensity_kg_kwh=self.grid_intensity_kg_kwh,
        )
