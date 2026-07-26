"""
API Aggregation Routes

Provides unified GET /api/v1/dashboard endpoint aggregating responses from Simulation,
Agent, and Analytics microservices in parallel.
"""

from typing import Any, Dict

from fastapi import APIRouter, Depends, Request

from shared.contracts.responses import SuccessResponse
from src.auth.rbac import AuthenticatedUser, UserRole, require_role
from src.orchestrator.orchestrator import GatewayOrchestrator

router = APIRouter(prefix="/api/v1", tags=["aggregation"])


def get_orchestrator(request: Request) -> GatewayOrchestrator:
    return request.app.state.gateway_orchestrator


@router.get(
    "/dashboard",
    response_model=SuccessResponse[Dict[str, Any]],
    dependencies=[Depends(require_role([UserRole.VIEWER, UserRole.OPERATOR, UserRole.ADMIN]))],
)
async def get_unified_dashboard(
    orchestrator: GatewayOrchestrator = Depends(get_orchestrator),
) -> SuccessResponse[Dict[str, Any]]:
    """
    Unified API Aggregation Endpoint.
    Queries Simulation, Agent, and Analytics Services in parallel and returns one consolidated payload.
    """
    aggregated_data = await orchestrator.get_aggregated_dashboard()
    return SuccessResponse(data=aggregated_data, message="Unified dashboard payload aggregated successfully.")
