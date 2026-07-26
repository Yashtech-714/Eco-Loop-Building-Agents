"""
Analytics Database Models

SQLAlchemy ORM models for Analytics Service data persistence:
- analytics_snapshots
- energy_kpis
- comfort_kpis
- carbon_kpis
- cost_kpis
- trend_points
- analytics_alerts
"""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any, Dict, Optional

from sqlalchemy import JSON, Boolean, DateTime, Float, Integer, String, Text
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column

from shared.database import BaseORMModel


class AnalyticsSnapshotORM(BaseORMModel):
    """ORM mapping for analytics_snapshots table."""

    __tablename__ = "analytics_snapshots"

    snapshot_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    simulation_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), nullable=False, index=True
    )
    timestep: Mapped[int] = mapped_column(Integer, nullable=False, index=True)
    sim_time: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    total_energy_kwh: Mapped[float] = mapped_column(Float, nullable=False)
    peak_demand_kw: Mapped[float] = mapped_column(Float, nullable=False)
    avg_pmv: Mapped[float] = mapped_column(Float, nullable=False)
    total_co2_kg: Mapped[float] = mapped_column(Float, nullable=False)
    total_cost_usd: Mapped[float] = mapped_column(Float, nullable=False)
    snapshot_json: Mapped[Dict[str, Any]] = mapped_column(JSON, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class AlertORM(BaseORMModel):
    """ORM mapping for analytics_alerts table."""

    __tablename__ = "analytics_alerts"

    alert_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    simulation_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), nullable=False, index=True
    )
    timestep: Mapped[int] = mapped_column(Integer, nullable=False)
    severity: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    category: Mapped[str] = mapped_column(String(50), nullable=False)
    message: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
