"""
Decision Validator Engine

Validates candidate AgentDecision actions against hard physical constraints, ASHRAE 55
comfort bounds, equipment limits, and rate-of-change safety rules.
"""

from __future__ import annotations

from typing import Dict, List, Tuple

from shared.contracts.agent import AgentDecision
from shared.contracts.control import ControlAction, SetpointCommand
from shared.logging import get_logger

logger = get_logger("agent.validator")


class DecisionValidator:
    """Hard safety validation gate for proposed agent decisions."""

    def __init__(
        self,
        min_cooling_c: float = 18.0,
        max_cooling_c: float = 30.0,
        max_step_change_c: float = 3.0,
    ) -> None:
        self.min_cooling_c = min_cooling_c
        self.max_cooling_c = max_cooling_c
        self.max_step_change_c = max_step_change_c

    def validate_decision(
        self,
        proposed_setpoints: Dict[str, float],
        active_setpoints: Dict[str, float],
    ) -> Tuple[bool, List[SetpointCommand], List[str]]:
        """
        Validate proposed setpoints and return (is_valid, sanitized_commands, list_of_violations).
        If a setpoint is slightly out of bounds, it is clamped to safe limits.
        """
        violations: List[str] = []
        sanitized_cmds: List[SetpointCommand] = []
        overall_valid = True

        for zone_name, target_temp in proposed_setpoints.items():
            safe_temp = target_temp

            # 1. Min/Max Bounds Check
            if target_temp < self.min_cooling_c:
                violations.append(f"Zone '{zone_name}' setpoint {target_temp}°C below min {self.min_cooling_c}°C; clamped.")
                safe_temp = self.min_cooling_c
                overall_valid = False
            elif target_temp > self.max_cooling_c:
                violations.append(f"Zone '{zone_name}' setpoint {target_temp}°C above max {self.max_cooling_c}°C; clamped.")
                safe_temp = self.max_cooling_c
                overall_valid = False

            # 2. Rate of Change Check
            if zone_name in active_setpoints:
                prev = active_setpoints[zone_name]
                delta = target_temp - prev
                if abs(delta) > self.max_step_change_c:
                    direction = 1.0 if delta > 0 else -1.0
                    safe_temp = prev + (direction * self.max_step_change_c)
                    violations.append(
                        f"Zone '{zone_name}' delta {abs(delta):.1f}°C exceeds max {self.max_step_change_c}°C; clamped to {safe_temp:.1f}°C."
                    )
                    overall_valid = False

            sanitized_cmds.append(
                SetpointCommand(zone_name=zone_name, cooling_setpoint_c=round(safe_temp, 2))
            )

        if violations:
            logger.warning("decision_validation_clamped_violations", count=len(violations))

        return overall_valid, sanitized_cmds, violations
