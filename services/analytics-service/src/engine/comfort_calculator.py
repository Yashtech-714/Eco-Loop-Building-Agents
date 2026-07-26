"""
Comfort Analytics Engine

Evaluates thermal comfort indicators (PMV, PPD, comfort hours, discomfort hours)
and checks compliance with ASHRAE Standard 55 (-0.5 <= PMV <= +0.5).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List

from shared.contracts.analytics import ComfortScore
from shared.contracts.metrics import BuildingMetrics
from shared.logging import get_logger

logger = get_logger("analytics.comfort_calculator")


@dataclass
class ComfortAnalysisResult:
    """Aggregated building thermal comfort analysis."""

    avg_pmv: float
    avg_ppd_pct: float
    comfort_pct: float
    is_ashrae_compliant: bool
    zone_scores: Dict[str, ComfortScore]
    thermal_violations_count: int


class ComfortAnalyzer:
    """Analyzer evaluating occupant thermal comfort against ASHRAE 55."""

    def analyze_comfort(self, metrics: BuildingMetrics) -> ComfortAnalysisResult:
        """Analyze building zone PMV/PPD metrics for ASHRAE 55 compliance."""
        zone_scores: Dict[str, ComfortScore] = {}
        total_pmv = 0.0
        total_ppd = 0.0
        violations = 0
        comfortable_zones = 0

        for zone_name, z in metrics.zones.items():
            is_comfortable = -0.5 <= z.pmv <= 0.5
            if not is_comfortable:
                violations += 1
            else:
                comfortable_zones += 1

            zone_scores[zone_name] = ComfortScore(
                zone_name=zone_name,
                avg_pmv=z.pmv,
                avg_ppd_pct=z.ppd_pct,
                comfort_hours=0.25 if is_comfortable else 0.0,
                discomfort_hours=0.0 if is_comfortable else 0.25,
                comfort_pct=100.0 if is_comfortable else 0.0,
            )

            total_pmv += z.pmv
            total_ppd += z.ppd_pct

        num_zones = max(1, len(metrics.zones))
        avg_pmv = total_pmv / num_zones
        avg_ppd = total_ppd / num_zones
        comfort_pct = (comfortable_zones / num_zones) * 100.0
        is_compliant = abs(avg_pmv) <= 0.5

        return ComfortAnalysisResult(
            avg_pmv=round(avg_pmv, 2),
            avg_ppd_pct=round(avg_ppd, 2),
            comfort_pct=round(comfort_pct, 1),
            is_ashrae_compliant=is_compliant,
            zone_scores=zone_scores,
            thermal_violations_count=violations,
        )
