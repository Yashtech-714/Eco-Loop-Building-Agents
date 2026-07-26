"""
Simulation Database Models

SQLAlchemy ORM models for the Simulation Service database schema:
- simulation_runs
- simulation_timesteps
- simulation_summaries
"""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any, Dict, Optional

from sqlalchemy import JSON, DateTime, Float, Integer, String, Text
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column

from shared.database import BaseORMModel


class SimulationRunORM(BaseORMModel):
    """ORM mapping for simulation_runs table."""

    __tablename__ = "simulation_runs"

    simulation_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    status: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    mode: Mapped[str] = mapped_column(String(50), nullable=False, default="AI_OPTIMIZED")
    idf_path: Mapped[str] = mapped_column(String(500), nullable=False)
    epw_path: Mapped[str] = mapped_column(String(500), nullable=False)
    episode_duration_hours: Mapped[int] = mapped_column(Integer, default=24)
    timesteps_per_hour: Mapped[int] = mapped_column(Integer, default=4)
    total_energy_kwh: Mapped[float] = mapped_column(Float, default=0.0)
    total_control_steps: Mapped[int] = mapped_column(Integer, default=0)
    wall_start_time: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    wall_end_time: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    error_message: Mapped[Optional[str]] = mapped_column(Text, nullable=True)


class SimulationTimestepORM(BaseORMModel):
    """ORM mapping for simulation_timesteps table."""

    __tablename__ = "simulation_timesteps"

    id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    simulation_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), nullable=False, index=True
    )
    timestep: Mapped[int] = mapped_column(Integer, nullable=False, index=True)
    sim_time: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    total_power_w: Mapped[float] = mapped_column(Float, nullable=False)
    hvac_power_w: Mapped[float] = mapped_column(Float, nullable=False)
    cumulative_energy_kwh: Mapped[float] = mapped_column(Float, nullable=False)
    avg_temperature_c: Mapped[float] = mapped_column(Float, nullable=False)
    avg_pmv: Mapped[float] = mapped_column(Float, nullable=False)
    outdoor_temp_c: Mapped[float] = mapped_column(Float, nullable=False)
    metrics_json: Mapped[Dict[str, Any]] = mapped_column(JSON, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class SimulationSummaryORM(BaseORMModel):
    """ORM mapping for simulation_summaries table."""

    __tablename__ = "simulation_summaries"

    simulation_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True
    )
    status: Mapped[str] = mapped_column(String(50), nullable=False)
    mode: Mapped[str] = mapped_column(String(50), nullable=False)
    total_energy_kwh: Mapped[float] = mapped_column(Float, nullable=False)
    peak_demand_w: Mapped[float] = mapped_column(Float, nullable=False)
    total_timesteps: int = mapped_column(Integer, nullable=False)
    summary_json: Mapped[Dict[str, Any]] = mapped_column(JSON, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
