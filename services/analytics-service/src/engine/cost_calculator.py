"""
Cost Analytics Engine

Computes electricity utility cost, time-of-use (TOU) pricing, peak demand charges,
and estimated financial cost savings vs baseline.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Optional

from shared.logging import get_logger

logger = get_logger("analytics.cost_calculator")


@dataclass
class CostAnalysisResult:
    """Calculated electricity utility cost breakdown."""

    total_cost_usd: float
    energy_charge_usd: float
    demand_charge_usd: float
    cost_savings_usd: Optional[float]
    savings_pct: Optional[float]


class CostAnalyzer:
    """Analyzer calculating electricity utility costs based on TOU tariffs and peak demand."""

    def __init__(
        self,
        off_peak_rate: float = 0.10,   # $0.10 / kWh
        on_peak_rate: float = 0.25,    # $0.25 / kWh
        demand_charge_rate: float = 15.0, # $15.00 / kW peak demand
    ) -> None:
        self.off_peak_rate = off_peak_rate
        self.on_peak_rate = on_peak_rate
        self.demand_charge_rate = demand_charge_rate

    def calculate_cost(
        self,
        total_kwh: float,
        peak_kw: float,
        sim_time: Optional[datetime] = None,
        baseline_kwh: Optional[float] = None,
    ) -> CostAnalysisResult:
        """Compute TOU energy cost, demand charge, and financial savings."""
        hour = sim_time.hour if sim_time else 12
        is_on_peak = 12 <= hour < 18  # 12 PM - 6 PM on-peak window
        rate = self.on_peak_rate if is_on_peak else self.off_peak_rate

        energy_charge = total_kwh * rate
        demand_charge = peak_kw * (self.demand_charge_rate / 96.0)  # Pro-rated for 24h run
        total_cost = energy_charge + demand_charge

        savings_usd = None
        savings_pct = None

        if baseline_kwh is not None and baseline_kwh > 0:
            baseline_cost = (baseline_kwh * rate) + (peak_kw * 1.1 * (self.demand_charge_rate / 96.0))
            savings_usd = baseline_cost - total_cost
            savings_pct = (savings_usd / baseline_cost) * 100.0

        return CostAnalysisResult(
            total_cost_usd=round(total_cost, 2),
            energy_charge_usd=round(energy_charge, 2),
            demand_charge_usd=round(demand_charge, 2),
            cost_savings_usd=round(savings_usd, 2) if savings_usd is not None else None,
            savings_pct=round(savings_pct, 1) if savings_pct is not None else None,
        )
