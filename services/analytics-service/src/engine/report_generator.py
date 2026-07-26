"""
Report Generator Engine

Generates structured simulation summary reports and exports in JSON and CSV formats.
"""

from __future__ import annotations

import csv
import io
import json
import uuid
from typing import Any, Dict, List

from shared.contracts.analytics import KPISnapshot
from shared.logging import get_logger

logger = get_logger("analytics.report_generator")


class ReportGenerator:
    """Generates structured analytics reports and export formatting."""

    def build_summary_report(self, kpi_snapshot: KPISnapshot) -> Dict[str, Any]:
        """Generate structured simulation summary report dictionary."""
        return {
            "report_id": str(uuid.uuid4()),
            "title": "Eco-Loop Simulation Performance Summary Report",
            "simulation_id": str(kpi_snapshot.simulation_id),
            "generated_at": str(kpi_snapshot.computed_at),
            "summary": {
                "total_energy_kwh": kpi_snapshot.total_energy_kwh,
                "peak_demand_kw": kpi_snapshot.peak_demand_kw,
                "decisions_made": kpi_snapshot.decisions_made,
                "avg_pmv": kpi_snapshot.building_comfort.avg_pmv if kpi_snapshot.building_comfort else 0.0,
                "total_co2_kg": kpi_snapshot.carbon.total_co2_kg if kpi_snapshot.carbon else 0.0,
            },
        }

    def export_csv(self, reports: List[Dict[str, Any]]) -> str:
        """Export list of report summaries to CSV format string."""
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(["report_id", "simulation_id", "total_energy_kwh", "peak_demand_kw", "decisions_made"])

        for r in reports:
            s = r.get("summary", {})
            writer.writerow([
                r.get("report_id"),
                r.get("simulation_id"),
                s.get("total_energy_kwh"),
                s.get("peak_demand_kw"),
                s.get("decisions_made"),
            ])

        return output.getvalue()
