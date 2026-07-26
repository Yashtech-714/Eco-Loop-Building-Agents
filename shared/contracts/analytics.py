"""
Analytics Contracts

Pydantic models for KPIs, comfort scores, carbon metrics, and dashboard data.
Owned by: Analytics Service.
Consumed by: API Gateway, Dashboard.
"""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class ComfortScore(BaseModel):
    """Aggregated thermal comfort score for a zone or the whole building."""

    zone_name: Optional[str] = Field(None, description="Zone name; None = building aggregate")
    avg_pmv: float = Field(..., description="Average Predicted Mean Vote")
    avg_ppd_pct: float = Field(..., ge=0.0, le=100.0, description="Average PPD (%)")
    comfort_hours: float = Field(0.0, ge=0.0, description="Hours with PMV within ±0.5")
    discomfort_hours: float = Field(0.0, ge=0.0, description="Hours with PMV outside ±0.5")
    comfort_pct: float = Field(0.0, ge=0.0, le=100.0, description="% of occupied hours comfortable")


class CarbonMetrics(BaseModel):
    """Carbon intensity and emissions metrics."""

    total_co2_kg: float = Field(0.0, ge=0.0, description="Total CO₂ equivalent emitted (kg)")
    baseline_co2_kg: Optional[float] = Field(None, description="Baseline CO₂ for comparison (kg)")
    carbon_savings_kg: Optional[float] = Field(None, description="CO₂ avoided vs baseline (kg)")
    carbon_savings_pct: Optional[float] = Field(None, description="% CO₂ reduction vs baseline")
    grid_intensity_kg_kwh: float = Field(0.82, ge=0.0, description="Grid carbon intensity (kgCO₂/kWh)")


class KPISnapshot(BaseModel):
    """
    Point-in-time KPI summary for the current simulation run.
    Broadcast via WebSocket to the dashboard after every timestep.
    """

    simulation_id: uuid.UUID
    timestep: int
    sim_time: Optional[datetime]
    computed_at: datetime = Field(default_factory=datetime.utcnow)

    # Energy KPIs
    total_energy_kwh: float = Field(0.0, ge=0.0)
    baseline_energy_kwh: Optional[float] = Field(None)
    energy_savings_kwh: Optional[float] = Field(None)
    energy_savings_pct: Optional[float] = Field(None)
    current_power_kw: float = Field(0.0, ge=0.0, description="Instantaneous building power (kW)")
    peak_demand_kw: float = Field(0.0, ge=0.0, description="Peak demand recorded this run (kW)")

    # Comfort KPIs
    building_comfort: Optional[ComfortScore] = Field(None)

    # Carbon KPIs
    carbon: Optional[CarbonMetrics] = Field(None)

    # Agent KPIs
    decisions_made: int = Field(0, ge=0)
    latest_explanation: str = Field("", description="Latest agent decision in plain English")


class TimeSeriesPoint(BaseModel):
    """A single data point for time-series chart rendering."""

    timestamp: datetime
    sim_time: Optional[datetime]
    value: float
    label: Optional[str] = None


class DashboardRecord(BaseModel):
    """
    Complete dashboard payload pushed via WebSocket.
    Aggregates all data needed to render the Overview page.
    """

    simulation_id: uuid.UUID
    kpis: KPISnapshot
    zone_comfort: dict[str, ComfortScore] = Field(default_factory=dict)
    recent_energy: list[TimeSeriesPoint] = Field(
        default_factory=list, description="Last 60 minutes of energy readings"
    )
    recent_power: list[TimeSeriesPoint] = Field(
        default_factory=list, description="Last 60 minutes of power readings"
    )
    ai_vs_baseline: Optional[list[TimeSeriesPoint]] = Field(
        None, description="AI vs baseline energy comparison series"
    )
