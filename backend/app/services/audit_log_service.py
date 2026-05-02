from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.audit_log import AuditLog


class AuditLogService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def record(
        self,
        *,
        action: str,
        actor_id: str | None = None,
        organization_id: str | None = None,
        target_type: str | None = None,
        target_id: str | None = None,
        metadata: dict | None = None,
    ) -> AuditLog:
        log = AuditLog(
            action=action,
            actor_id=actor_id,
            organization_id=organization_id,
            target_type=target_type,
            target_id=target_id,
            metadata_json=metadata or {},
        )
        self.session.add(log)
        await self.session.flush()
        return log

    async def list(
        self,
        *,
        organization_ids: list[str],
        action: str | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> list[AuditLog]:
        statement = (
            select(AuditLog)
            .order_by(AuditLog.created_at.desc())
            .limit(limit)
            .offset(offset)
        )
        if organization_ids:
            statement = statement.where(AuditLog.organization_id.in_(organization_ids))
        if action:
            statement = statement.where(AuditLog.action == action)
        result = await self.session.execute(statement)
        return list(result.scalars().all())
