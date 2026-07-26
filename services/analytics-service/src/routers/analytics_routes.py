"""
Analytics REST API Routes

Read-only endpoints for energy KPIs, thermal comfort scores, grid carbon emissions,
utility cost analysis, trends, alerts, reports, and real-time dashboard snapshots.
"""

import uuid
from typing import Any, Dict, List

from fastapi import APIRouter, Depends, Request

from shared.contracts.analytics import CarbonMetrics, ComfortScore, DashboardRecord, KPISnapshot
from shared.contracts.responses import SuccessResponse
from shared.exceptions import NotFoundError
from src.orchestrator.orchestrator import AnalyticsOrchestrator

router = APIRouter(prefix="/analytics", tags=["analytics"])


def get_orchestrator(request: Request) -> AnalyticsOrchestrator:
    return request.app.state.analytics_orchestrator


@router.get("/dashboard", response_model=SuccessResponse[DashboardRecord])
async def get_dashboard(
    orchestrator: AnalyticsOrchestrator = Depends(get_orchestrator),
) -> SuccessResponse[DashboardRecord]:
    """Get latest aggregated DashboardRecord snapshot for frontend rendering."""
    if not orchestrator.latest_dashboard_record:
        # Generate dummy fallback dashboard record if no telemetry received yet
        sim_id = uuid.uuid4()
        snapshot = KPISnapshot(
            simulation_id=sim_id,
            timestep=0,
            sim_time=None,
            total_energy_kwh=0.0,
            current_power_kw=0.0,
            peak_demand_kw=0.0,
            latest_explanation="Analytics Service online. Waiting for simulation telemetry...",
        )
        record = DashboardRecord(simulation_id=sim_id, kpis=snapshot)
        return SuccessResponse(data=record)

    return SuccessResponse(data=orchestrator.latest_dashboard_record)


@router.get("/kpi", response_model=SuccessResponse[KPISnapshot])
async def get_latest_kpi(
    orchestrator: AnalyticsOrchestrator = Depends(get_orchestrator),
) -> SuccessResponse[KPISnapshot]:
    """Get latest KPISnapshot."""
    if not orchestrator.latest_kpi_snapshot:
        raise NotFoundError("No KPI snapshot available yet.")
    return SuccessResponse(data=orchestrator.latest_kpi_snapshot)


@router.get("/comfort", response_model=SuccessResponse[Dict[str, Any]])
async def get_comfort_analytics(
    orchestrator: AnalyticsOrchestrator = Depends(get_orchestrator),
) -> SuccessResponse[Dict[str, Any]]:
    """Get zone comfort scores and ASHRAE 55 compliance status."""
    if not orchestrator.history:
        return SuccessResponse(data={"status": "waiting_for_telemetry"})

    latest_metrics = orchestrator.history[-1]
    result = orchestrator.comfort_analyzer.analyze_comfort(latest_metrics)
    return SuccessResponse(
        data={
            "avg_pmv": result.avg_pmv,
            "avg_ppd_pct": result.avg_ppd_pct,
            "comfort_pct": result.comfort_pct,
            "is_ashrae_compliant": result.is_ashrae_compliant,
            "thermal_violations_count": result.thermal_violations_count,
        }
    )


@router.get("/carbon", response_model=SuccessResponse[CarbonMetrics])
async def get_carbon_analytics(
    orchestrator: AnalyticsOrchestrator = Depends(get_orchestrator),
) -> SuccessResponse[CarbonMetrics]:
    """Get grid carbon intensity and emissions analysis."""
    if not orchestrator.latest_kpi_snapshot or not orchestrator.latest_kpi_snapshot.carbon:
        # Fallback default
        return SuccessResponse(data=CarbonMetrics(total_co2_kg=0.0))
    return SuccessResponse(data=orchestrator.latest_kpi_snapshot.carbon)


@router.get("/cost", response_model=SuccessResponse[Dict[str, Any]])
async def get_cost_analytics(
    orchestrator: AnalyticsOrchestrator = Depends(get_orchestrator),
) -> SuccessResponse[Dict[str, Any]]:
    """Get electricity utility cost breakdown and projected savings."""
    if not orchestrator.history:
        return SuccessResponse(data={"status": "waiting_for_telemetry"})

    latest_metrics = orchestrator.history[-1]
    kpis = orchestrator.kpi_engine.calculate_kpis(latest_metrics, orchestrator.history)
    cost = orchestrator.cost_analyzer.calculate_cost(latest_metrics.cumulative_energy_kwh, kpis.peak_demand_kw, latest_metrics.sim_time)

    return SuccessResponse(
        data={
            "total_cost_usd": cost.total_cost_usd,
            "energy_charge_usd": cost.energy_charge_usd,
            "demand_charge_usd": cost.demand_charge_usd,
            "cost_savings_usd": cost.cost_savings_usd,
            "savings_pct": cost.savings_pct,
        }
    )


@router.get("/alerts", response_model=SuccessResponse[List[dict]])
async def get_active_alerts(
    orchestrator: AnalyticsOrchestrator = Depends(get_orchestrator),
) -> SuccessResponse[List[dict]]:
    """Get active operational alerts list."""
    data = [
        {
            "alert_id": str(a.alert_id),
            "severity": a.severity.value,
            "category": a.category,
            "message": a.message,
            "created_at": str(a.created_at),
        }
        for a in orchestrator.active_alerts
    ]
    return SuccessResponse(data=data)


@router.get("/reports", response_model=SuccessResponse[Dict[str, Any]])
async def get_summary_report(
    orchestrator: AnalyticsOrchestrator = Depends(get_orchestrator),
) -> SuccessResponse[Dict[str, Any]]:
    """Generate simulation performance summary report."""
    if not orchestrator.latest_kpi_snapshot:
        raise NotFoundError("Cannot generate report. No telemetry snapshot available.")

    report = orchestrator.report_generator.build_summary_report(orchestrator.latest_kpi_snapshot)
    return SuccessResponse(data=report)
