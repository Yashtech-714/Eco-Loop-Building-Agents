"""
Gateway Database Models

SQLAlchemy ORM models for Gateway audit logging:
- gateway_audit_logs
"""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any, Dict, Optional

from sqlalchemy import JSON, DateTime, Integer, String, Text
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column

from shared.database import BaseORMModel


class GatewayAuditLogORM(BaseORMModel):
    """ORM mapping for gateway_audit_logs table."""

    __tablename__ = "gateway_audit_logs"

    log_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    request_id: Mapped[Optional[str]] = mapped_column(String(100), nullable=True, index=True)
    username: Mapped[str] = mapped_column(String(100), nullable=False, default="anonymous")
    role: Mapped[str] = mapped_column(String(50), nullable=False, default="Viewer")
    method: Mapped[str] = mapped_column(String(10), nullable=False)
    path: Mapped[str] = mapped_column(String(500), nullable=False)
    status_code: Mapped[int] = mapped_column(Integer, nullable=False)
    duration_ms: Mapped[float] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
