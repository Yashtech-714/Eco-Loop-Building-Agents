"""Audit Repository."""

import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from shared.database import BaseRepository
from src.database.models import GatewayAuditLogORM


class AuditRepository(BaseRepository[GatewayAuditLogORM, uuid.UUID]):
    """Repository for GatewayAuditLogORM."""

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, GatewayAuditLogORM)
