"""
Metrics REST Endpoints

Handles live telemetry and metrics querying: /metrics/live, /metrics/history, /metrics/latest.
"""

from typing import List, Optional

from fastapi import APIRouter, Depends, Query, Request

from shared.contracts.metrics import BuildingMetrics
from shared.contracts.responses import SuccessResponse
from shared.exceptions import SimulationNotRunningError
from src.engine.manager import SimulationManager

router = APIRouter(prefix="/metrics", tags=["metrics"])


def get_manager(request: Request) -> SimulationManager:
    return request.app.state.simulation_manager


@router.get("/live", response_model=SuccessResponse[BuildingMetrics])
async def get_live_metrics(
    manager: SimulationManager = Depends(get_manager),
) -> SuccessResponse[BuildingMetrics]:
    """Get live building metrics for the current timestep."""
    metrics = manager.ring_buffer.get_latest()
    if not metrics:
        # Advance simulation one step to generate metrics if in mock mode
        if manager.is_running:
            metrics = await manager.advance_timestep()
        else:
            raise SimulationNotRunningError("No live metrics available. Simulation is not running.")

    return SuccessResponse(data=metrics)


@router.get("/latest", response_model=SuccessResponse[BuildingMetrics])
async def get_latest_metrics(
    manager: SimulationManager = Depends(get_manager),
) -> SuccessResponse[BuildingMetrics]:
    """Get latest cached building metrics snapshot."""
    metrics = manager.ring_buffer.get_latest()
    if not metrics:
        raise SimulationNotRunningError("No metrics available in memory.")
    return SuccessResponse(data=metrics)


@router.get("/history", response_model=SuccessResponse[List[BuildingMetrics]])
async def get_metrics_history(
    limit: int = Query(50, ge=1, le=500),
    manager: SimulationManager = Depends(get_manager),
) -> SuccessResponse[List[BuildingMetrics]]:
    """Get rolling ring buffer metrics history."""
    history = manager.ring_buffer.get_history(limit=limit)
    return SuccessResponse(data=history)
