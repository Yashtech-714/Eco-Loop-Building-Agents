"""
Simulation Lifecycle REST Endpoints

Handles simulation control operations: start, stop, pause, resume, restart, status, current.
"""

from fastapi import APIRouter, Depends, Request

from shared.contracts.responses import SuccessResponse
from shared.contracts.simulation import SimulationConfig, SimulationState
from src.engine.manager import SimulationManager

router = APIRouter(prefix="/simulation", tags=["simulation-lifecycle"])


def get_manager(request: Request) -> SimulationManager:
    """Dependency for retrieving SimulationManager instance from app state."""
    return request.app.state.simulation_manager


@router.post("/start", response_model=SuccessResponse[SimulationState])
async def start_simulation(
    config: SimulationConfig,
    manager: SimulationManager = Depends(get_manager),
) -> SuccessResponse[SimulationState]:
    """Start a new simulation run instance."""
    state = await manager.start_simulation(config)
    return SuccessResponse(data=state, message="Simulation started successfully.")


@router.post("/stop", response_model=SuccessResponse[SimulationState])
async def stop_simulation(
    manager: SimulationManager = Depends(get_manager),
) -> SuccessResponse[SimulationState]:
    """Stop the active simulation run."""
    state = await manager.stop_simulation()
    return SuccessResponse(data=state, message="Simulation stopped successfully.")


@router.post("/pause", response_model=SuccessResponse[SimulationState])
async def pause_simulation(
    manager: SimulationManager = Depends(get_manager),
) -> SuccessResponse[SimulationState]:
    """Pause the running simulation execution."""
    state = await manager.pause_simulation()
    return SuccessResponse(data=state, message="Simulation paused.")


@router.post("/resume", response_model=SuccessResponse[SimulationState])
async def resume_simulation(
    manager: SimulationManager = Depends(get_manager),
) -> SuccessResponse[SimulationState]:
    """Resume a paused simulation."""
    state = await manager.resume_simulation()
    return SuccessResponse(data=state, message="Simulation resumed.")


@router.post("/restart", response_model=SuccessResponse[SimulationState])
async def restart_simulation(
    manager: SimulationManager = Depends(get_manager),
) -> SuccessResponse[SimulationState]:
    """Restart the active simulation run."""
    state = await manager.restart_simulation()
    return SuccessResponse(data=state, message="Simulation restarted.")


@router.get("/status", response_model=SuccessResponse[SimulationState])
async def get_status(
    manager: SimulationManager = Depends(get_manager),
) -> SuccessResponse[SimulationState]:
    """Get status summary of current simulation."""
    state = manager.get_state()
    return SuccessResponse(data=state)


@router.get("/current", response_model=SuccessResponse[SimulationState])
async def get_current(
    manager: SimulationManager = Depends(get_manager),
) -> SuccessResponse[SimulationState]:
    """Get active simulation state."""
    state = manager.get_state()
    return SuccessResponse(data=state)
