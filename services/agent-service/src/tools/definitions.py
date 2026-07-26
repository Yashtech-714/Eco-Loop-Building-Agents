"""
Concrete Tool Handlers

Implements agent tool handlers:
- ReadLiveMetricsTool
- ReadSimulationStateTool
- ReadWeatherTool
- ApplySetpointsTool (invokes Simulation Service REST API via ResilientHttpClient)
- ReadHistoricalPerformanceTool
- ReadBuildingConfigurationTool
"""

from __future__ import annotations

import uuid
from typing import Any, Dict, Optional

from shared.contracts.control import ControlAction, SetpointCommand
from shared.contracts.metrics import BuildingMetrics
from shared.http.client import ResilientHttpClient
from shared.logging import get_logger
from src.tools.registry import ToolRegistry

logger = get_logger("agent.tools")


async def apply_setpoints_handler(
    simulation_id: str,
    timestep: int,
    zone_setpoints: Dict[str, float],
    sim_client: ResilientHttpClient,
) -> Dict[str, Any]:
    """
    ApplySetpointsTool handler.
    Invokes the Simulation Service REST API `POST /setpoints` to actuate EnergyPlus.
    """
    sim_uuid = uuid.UUID(simulation_id) if isinstance(simulation_id, str) else simulation_id
    cmd_list = [
        SetpointCommand(zone_name=z, cooling_setpoint_c=temp)
        for z, temp in zone_setpoints.items()
    ]
    action = ControlAction(
        simulation_id=sim_uuid,
        agent_decision_id=uuid.uuid4(),
        timestep=timestep,
        zone_setpoints=cmd_list,
    )

    resp = await sim_client.post(
        "/setpoints",
        json_data=action.model_dump(mode="json"),
    )
    return resp if isinstance(resp, dict) else {"status": "ok", "raw": str(resp)}


async def read_live_metrics_handler(sim_client: ResilientHttpClient) -> Dict[str, Any]:
    """Read live metrics from Simulation Service GET /metrics/live."""
    resp = await sim_client.get("/metrics/live")
    return resp if isinstance(resp, dict) else {"metrics": str(resp)}


def register_default_tools(registry: ToolRegistry, sim_client: ResilientHttpClient) -> None:
    """Register all standard agent tools into registry."""

    async def _apply_setpoints(simulation_id: str, timestep: int, zone_setpoints: Dict[str, float]) -> Dict[str, Any]:
        return await apply_setpoints_handler(simulation_id, timestep, zone_setpoints, sim_client)

    async def _read_live_metrics() -> Dict[str, Any]:
        return await read_live_metrics_handler(sim_client)

    registry.register_tool(
        name="ApplySetpointsTool",
        description="Apply target cooling thermostat setpoints to EnergyPlus zones via Simulation Service API.",
        handler=_apply_setpoints,
    )

    registry.register_tool(
        name="ReadLiveMetricsTool",
        description="Read live building metrics (zone temperatures, PMV, power) from Simulation Service.",
        handler=_read_live_metrics,
    )
