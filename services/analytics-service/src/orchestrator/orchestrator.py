"""
Analytics Orchestrator Engine

Coordinates event ingestion, calculations across analytics engines (KPI, Comfort, Carbon, Cost,
Trends, Alerts), Redis cache updates, and live WebSocket broadcasts to dashboard clients.
"""

from __future__ import annotations

import uuid
from typing import Dict, List, Optional

from shared.contracts.analytics import (
    CarbonMetrics,
    ComfortScore,
    DashboardRecord,
    KPISnapshot,
)
from shared.contracts.metrics import BuildingMetrics
from shared.logging import get_logger
from shared.utils import utcnow
from src.cache.analytics_cache import AnalyticsCache
from src.engine.alert_engine import AlertEngine, AlertRecord
from src.engine.carbon_calculator import CarbonAnalyzer
from src.engine.comfort_calculator import ComfortAnalyzer
from src.engine.cost_calculator import CostAnalyzer
from src.engine.kpi_engine import KPIEngine
from src.engine.report_generator import ReportGenerator
from src.engine.trend_analyzer import TrendAnalyzer
from src.websocket.manager import ConnectionManager

logger = get_logger("analytics.orchestrator")


class AnalyticsOrchestrator:
    """Orchestrator for managing Analytics Service computations and live streaming."""

    def __init__(
        self,
        ws_manager: ConnectionManager,
        cache: Optional[AnalyticsCache] = None,
        grid_carbon_intensity: float = 0.82,
    ) -> None:
        self.ws_manager = ws_manager
        self.cache = cache

        self.kpi_engine = KPIEngine()
        self.comfort_analyzer = ComfortAnalyzer()
        self.carbon_analyzer = CarbonAnalyzer(grid_intensity_kg_kwh=grid_carbon_intensity)
        self.cost_analyzer = CostAnalyzer()
        self.trend_analyzer = TrendAnalyzer()
        self.alert_engine = AlertEngine()
        self.report_generator = ReportGenerator()

        self.history: List[BuildingMetrics] = []
        self.active_alerts: List[AlertRecord] = []
        self.latest_kpi_snapshot: Optional[KPISnapshot] = None
        self.latest_dashboard_record: Optional[DashboardRecord] = None
        self.latest_explanation: str = "Operating in autonomous AI optimization mode."

    async def process_metrics_telemetry(self, metrics: BuildingMetrics) -> DashboardRecord:
        """Process BuildingMetrics event, compute all KPIs, check alerts, and broadcast dashboard."""
        self.history.append(metrics)
        if len(self.history) > 200:
            self.history.pop(0)

        # 1. Energy KPIs
        kpis = self.kpi_engine.calculate_kpis(metrics, self.history)

        # 2. Comfort Analysis
        comfort = self.comfort_analyzer.analyze_comfort(metrics)

        # 3. Carbon Analysis
        carbon = self.carbon_analyzer.calculate_carbon(metrics.cumulative_energy_kwh)

        # 4. Cost Analysis
        cost = self.cost_analyzer.calculate_cost(metrics.cumulative_energy_kwh, kpis.peak_demand_kw, metrics.sim_time)

        # 5. Check Alerts
        new_alerts = self.alert_engine.check_alerts(metrics)
        self.active_alerts.extend(new_alerts)

        # 6. Trends
        energy_trends = self.trend_analyzer.extract_energy_trend(self.history)
        power_trends = self.trend_analyzer.extract_power_trend(self.history)

        # 7. Construct KPISnapshot
        building_comfort = ComfortScore(
            avg_pmv=comfort.avg_pmv,
            avg_ppd_pct=comfort.avg_ppd_pct,
            comfort_pct=comfort.comfort_pct,
        )

        snapshot = KPISnapshot(
            simulation_id=metrics.simulation_id,
            timestep=metrics.timestep,
            sim_time=metrics.sim_time,
            total_energy_kwh=kpis.total_energy_kwh,
            current_power_kw=kpis.current_power_kw,
            peak_demand_kw=kpis.peak_demand_kw,
            building_comfort=building_comfort,
            carbon=carbon,
            latest_explanation=self.latest_explanation,
        )
        self.latest_kpi_snapshot = snapshot

        # 8. Construct DashboardRecord
        dashboard = DashboardRecord(
            simulation_id=metrics.simulation_id,
            kpis=snapshot,
            zone_comfort=comfort.zone_scores,
            recent_energy=energy_trends[-30:],
            recent_power=power_trends[-30:],
        )
        self.latest_dashboard_record = dashboard

        # Cache in Redis if available
        if self.cache:
            await self.cache.cache_kpi_snapshot(snapshot)

        # Broadcast payload via WebSocket to Dashboard
        await self.ws_manager.broadcast_dashboard(dashboard)

        logger.info(
            "analytics_telemetry_processed",
            simulation_id=str(metrics.simulation_id),
            timestep=metrics.timestep,
            energy_kwh=kpis.total_energy_kwh,
            alerts_count=len(new_alerts),
        )

        return dashboard
