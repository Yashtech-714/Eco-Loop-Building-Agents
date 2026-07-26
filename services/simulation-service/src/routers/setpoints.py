"""
Setpoint Injection REST Endpoint

Handles receiving validated ControlAction objects from the Agent Service: POST /setpoints.
"""

from fastapi import APIRouter, Depends, Request

from shared.contracts.control import ControlAction
from shared.contracts.responses import SuccessResponse
from src.engine.manager import SimulationManager

router = APIRouter(tags=["setpoints"])


def get_manager(request: Request) -> SimulationManager:
    return request.app.state.simulation_manager


@router.post("/setpoints", response_model=SuccessResponse[dict])
async def apply_setpoints(
    action: ControlAction,
    manager: SimulationManager = Depends(get_manager),
) -> SuccessResponse[dict]:
    """
    Receive validated ControlAction decision from Agent Service and actuate EnergyPlus setpoints.
    """
    success = await manager.apply_control_action(action)
    return SuccessResponse(
        data={
            "action_id": str(action.action_id),
            "applied": success,
            "applied_setpoints": manager.injector.get_applied_setpoints(),
        },
        message="Control action setpoints applied." if success else "Failed to apply setpoints.",
    )
