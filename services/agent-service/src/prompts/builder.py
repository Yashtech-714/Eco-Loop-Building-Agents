"""
Prompt Builder Engine

Constructs structured, token-efficient LLM system and user prompts incorporating
live telemetry, memory context, active objectives, available tools, and JSON output schemas.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from shared.contracts.metrics import BuildingMetrics
from shared.logging import get_logger

logger = get_logger("agent.prompt_builder")


SYSTEM_PROMPT_TEMPLATE = """You are an expert Physical AI Building Energy Optimization Agent.
Your objective is to optimize building HVAC operational setpoints to minimize energy consumption while maintaining occupant thermal comfort.

RULES:
1. Always analyze building metrics, weather, and occupancy before proposing changes.
2. Maintain zone temperatures within acceptable comfort bounds (PMV between -0.5 and +0.5).
3. Do not change setpoints by more than 3.0°C per timestep.
4. Output your decision ONLY in valid JSON matching the requested JSON schema.
"""


USER_PROMPT_TEMPLATE = """CURRENT BUILDING STATUS:
Sim Time: {sim_time}
Timestep: {timestep}

OUTDOOR WEATHER:
Temp: {outdoor_temp}°C | RH: {outdoor_rh}% | Solar: {solar_irradiance} W/m²

ZONE TELEMETRY:
{zone_table}

ACTIVE OBJECTIVES:
{objectives}

MEMORY CONTEXT:
{memory_context}

Respond with a JSON object with this format:
```json
{{
  "explanation": "<1-2 sentence human readable summary>",
  "confidence_score": <float between 0.0 and 1.0>,
  "proposed_setpoints": {{
    "<zone_name>": <cooling_setpoint_c>
  }},
  "fan_speed": <float 0.0-1.0 or null>
}}
```
"""


class PromptBuilder:
    """Builder class constructing prompts for LLM reasoning."""

    def __init__(self, system_template: str = SYSTEM_PROMPT_TEMPLATE) -> None:
        self.system_template = system_template

    def build_user_prompt(
        self,
        metrics: BuildingMetrics,
        objectives: List[str],
        memory_context: Optional[List[str]] = None,
    ) -> str:
        """Format metrics, weather, and memory into structured user prompt."""
        # Format Zone Table
        zone_lines = []
        for zone_name, z in metrics.zones.items():
            zone_lines.append(
                f"- {zone_name}: Temp={z.temperature_c}°C, Setpoint={z.thermostat_setpoint_c}°C, "
                f"PMV={z.pmv}, Occupants={z.occupancy_count}, Mode={z.hvac_mode}"
            )
        zone_table = "\n".join(zone_lines) if zone_lines else "No zone data"

        objectives_str = "\n".join(f"- {obj}" for obj in objectives) if objectives else "- MINIMIZE_ENERGY"
        memory_str = "\n".join(f"- {m}" for m in (memory_context or [])) if memory_context else "- No past history"

        return USER_PROMPT_TEMPLATE.format(
            sim_time=str(metrics.sim_time),
            timestep=metrics.timestep,
            outdoor_temp=metrics.weather.outdoor_temperature_c,
            outdoor_rh=metrics.weather.outdoor_humidity_pct,
            solar_irradiance=metrics.weather.solar_irradiance_wm2,
            zone_table=zone_table,
            objectives=objectives_str,
            memory_context=memory_str,
        )
