from __future__ import annotations

from datetime import UTC, datetime, timedelta

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.enums import SecurityEventType, SecuritySeverity
from app.models.security_event import SecurityEvent


class SecurityEventService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def record(
        self,
        *,
        event_type: SecurityEventType,
        severity: SecuritySeverity = SecuritySeverity.INFO,
        organization_id: str | None = None,
        user_id: str | None = None,
        ip_address: str | None = None,
        user_agent: str | None = None,
        metadata: dict | None = None,
    ) -> SecurityEvent:
        event = SecurityEvent(
            event_type=event_type,
            severity=severity,
            organization_id=organization_id,
            user_id=user_id,
            ip_address=ip_address,
            user_agent=user_agent,
            metadata_json=metadata or {},
        )
        self.session.add(event)
        await self.session.flush()
        return event

    async def list(
        self,
        *,
        organization_ids: list[str],
        event_type: SecurityEventType | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> list[SecurityEvent]:
        statement = (
            select(SecurityEvent)
            .order_by(SecurityEvent.created_at.desc())
            .limit(limit)
            .offset(offset)
        )
        if organization_ids:
            statement = statement.where(
                (SecurityEvent.organization_id.in_(organization_ids))
                | (SecurityEvent.organization_id.is_(None))
            )
        if event_type:
            statement = statement.where(SecurityEvent.event_type == event_type)
        result = await self.session.execute(statement)
        return list(result.scalars().all())

    async def events_since(self, *, days: int) -> list[SecurityEvent]:
        since = datetime.now(UTC) - timedelta(days=days)
        result = await self.session.execute(
            select(SecurityEvent).where(SecurityEvent.created_at >= since)
        )
        return list(result.scalars().all())
