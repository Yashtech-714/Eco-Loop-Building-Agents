"""
Alert Engine

Evaluates telemetry and KPIs against operational safety rules to generate
Warning, Critical, and Information alerts (e.g. high power draw, PMV discomfort).
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import List

from shared.contracts.metrics import BuildingMetrics
from shared.logging import get_logger
from shared.utils import utcnow

logger = get_logger("analytics.alert_engine")


class AlertSeverity(str, Enum):
    """Alert severity levels."""

    INFO = "INFO"
    WARNING = "WARNING"
    CRITICAL = "CRITICAL"


@dataclass
class AlertRecord:
    """Alert event record."""

    alert_id: uuid.UUID
    simulation_id: uuid.UUID
    timestep: int
    severity: AlertSeverity
    category: str
    message: str
    created_at: datetime = field(default_factory=utcnow)


class AlertEngine:
    """Engine monitoring building metrics for rule-based alert conditions."""

    def __init__(self, power_critical_kw: float = 30.0, pmv_warning_threshold: float = 1.0) -> None:
        self.power_critical_kw = power_critical_kw
        self.pmv_warning_threshold = pmv_warning_threshold

    def check_alerts(self, metrics: BuildingMetrics) -> List[AlertRecord]:
        """Evaluate metrics against alert thresholds."""
        alerts: List[AlertRecord] = []
        power_kw = metrics.total_power_w / 1000.0

        # 1. Critical Power Alert
        if power_kw > self.power_critical_kw:
            alert = AlertRecord(
                alert_id=uuid.uuid4(),
                simulation_id=metrics.simulation_id,
                timestep=metrics.timestep,
                severity=AlertSeverity.CRITICAL,
                category="HIGH_POWER_DEMAND",
                message=f"Critical power draw: {power_kw:.1f} kW exceeds threshold {self.power_critical_kw} kW.",
            )
            alerts.append(alert)
            logger.warning("alert_generated", severity="CRITICAL", category="HIGH_POWER_DEMAND")

        # 2. PMV Comfort Discomfort Alert
        avg_pmv = metrics.avg_pmv if metrics.avg_pmv is not None else 0.0
        if abs(avg_pmv) > self.pmv_warning_threshold:
            alert = AlertRecord(
                alert_id=uuid.uuid4(),
                simulation_id=metrics.simulation_id,
                timestep=metrics.timestep,
                severity=AlertSeverity.WARNING,
                category="THERMAL_DISCOMFORT",
                message=f"Thermal discomfort detected: Average PMV {avg_pmv:.2f} exceeds threshold ±{self.pmv_warning_threshold}.",
            )
            alerts.append(alert)
            logger.warning("alert_generated", severity="WARNING", category="THERMAL_DISCOMFORT")

        return alerts
