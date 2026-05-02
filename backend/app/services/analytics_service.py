from __future__ import annotations

from datetime import UTC, datetime, timedelta

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.api_key import ApiKey
from app.models.application import Application
from app.models.enums import ApiKeyStatus, SecurityEventType
from app.models.security_event import SecurityEvent
from app.models.session import UserSession
from app.models.user import User


class AnalyticsService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def overview(self) -> dict:
        now = datetime.now(UTC)
        today = now - timedelta(days=1)
        total_users = await self.session.scalar(select(func.count()).select_from(User))
        active_users = await self.session.scalar(
            select(func.count()).select_from(User).where(User.is_active.is_(True))
        )
        failed_logins = await self.session.scalar(
            select(func.coalesce(func.sum(User.failed_login_count), 0))
        )
        active_sessions = await self.session.scalar(
            select(func.count())
            .select_from(UserSession)
            .where(UserSession.revoked_at.is_(None), UserSession.expires_at > now)
        )
        api_keys_created = await self.session.scalar(
            select(func.count()).select_from(ApiKey)
        )
        revoked_keys = await self.session.scalar(
            select(func.count())
            .select_from(ApiKey)
            .where(ApiKey.status == ApiKeyStatus.REVOKED)
        )
        security_events_today = await self.session.scalar(
            select(func.count())
            .select_from(SecurityEvent)
            .where(SecurityEvent.created_at >= today)
        )
        apps = await self.session.execute(
            select(Application.name, Application.environment)
            .order_by(Application.created_at.desc())
            .limit(5)
        )
        return {
            "total_users": int(total_users or 0),
            "active_users": int(active_users or 0),
            "failed_logins": int(failed_logins or 0),
            "active_sessions": int(active_sessions or 0),
            "api_keys_created": int(api_keys_created or 0),
            "revoked_keys": int(revoked_keys or 0),
            "security_events_today": int(security_events_today or 0),
            "top_applications_by_login": [
                {"name": name, "environment": environment.value, "login_count": 0}
                for name, environment in apps.all()
            ],
        }

    async def logins(self) -> list[dict]:
        events = await self.session.execute(
            select(SecurityEvent)
            .where(
                SecurityEvent.event_type.in_(
                    [SecurityEventType.LOGIN_SUCCESS, SecurityEventType.LOGIN_FAILED]
                )
            )
            .order_by(SecurityEvent.created_at.desc())
            .limit(30)
        )
        return [
            {
                "date": event.created_at.date().isoformat(),
                "count": 1,
                "type": event.event_type.value,
            }
            for event in events.scalars().all()
        ]

    async def security_events(self) -> list[dict]:
        events = await self.session.execute(
            select(SecurityEvent).order_by(SecurityEvent.created_at.desc()).limit(30)
        )
        return [
            {
                "date": event.created_at.date().isoformat(),
                "count": 1,
                "type": event.event_type.value,
            }
            for event in events.scalars().all()
        ]
