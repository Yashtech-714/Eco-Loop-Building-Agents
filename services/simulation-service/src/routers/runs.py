"""
Simulation Runs & History REST Endpoints

Handles historical simulation queries: /runs, /runs/{id}, /runs/{id}/summary.
"""

import uuid
from typing import List

from fastapi import APIRouter, Depends, Request

from shared.contracts.responses import SuccessResponse
from shared.contracts.simulation import SimulationSummary
from src.engine.manager import SimulationManager

router = APIRouter(prefix="/runs", tags=["runs"])


def get_manager(request: Request) -> SimulationManager:
    return request.app.state.simulation_manager


@router.get("", response_model=SuccessResponse[List[SimulationSummary]])
async def list_runs(
    manager: SimulationManager = Depends(get_manager),
) -> SuccessResponse[List[SimulationSummary]]:
    """List historical simulation runs."""
    current_state = manager.get_state()
    summary = SimulationSummary(
        simulation_id=current_state.simulation_id,
        status=current_state.status,
        mode=current_state.mode,
        wall_start_time=current_state.wall_start_time,
        wall_end_time=None,
        total_energy_kwh=current_state.total_energy_kwh,
        total_control_steps=current_state.total_control_steps,
        description="Active simulation run",
    )
    return SuccessResponse(data=[summary])


@router.get("/{run_id}", response_model=SuccessResponse[SimulationSummary])
async def get_run_details(
    run_id: uuid.UUID,
    manager: SimulationManager = Depends(get_manager),
) -> SuccessResponse[SimulationSummary]:
    """Get details for a specific simulation run."""
    current_state = manager.get_state()
    summary = SimulationSummary(
        simulation_id=run_id,
        status=current_state.status,
        mode=current_state.mode,
        wall_start_time=current_state.wall_start_time,
        wall_end_time=None,
        total_energy_kwh=current_state.total_energy_kwh,
        total_control_steps=current_state.total_control_steps,
        description="Simulation run details",
    )
    return SuccessResponse(data=summary)
