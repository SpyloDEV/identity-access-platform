from __future__ import annotations

from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundError, PermissionDeniedError
from app.models.enums import SecurityEventType
from app.models.session import UserSession
from app.services.security_event_service import SecurityEventService


class SessionService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.security_events = SecurityEventService(session)

    async def list(self, *, user_id: str) -> list[UserSession]:
        result = await self.session.execute(
            select(UserSession)
            .where(UserSession.user_id == user_id)
            .order_by(UserSession.last_seen_at.desc())
        )
        return list(result.scalars().all())

    async def revoke(self, *, actor_id: str, session_id: str) -> UserSession:
        user_session = await self.session.get(UserSession, session_id)
        if user_session is None:
            raise NotFoundError("Session not found.")
        if user_session.user_id != actor_id:
            raise PermissionDeniedError("You can only revoke your own sessions.")
        user_session.revoked_at = datetime.now(UTC)
        await self.security_events.record(
            event_type=SecurityEventType.SESSION_REVOKED,
            user_id=actor_id,
            metadata={"session_id": session_id},
        )
        await self.session.flush()
        return user_session

    async def revoke_others(
        self, *, user_id: str, keep_session_id: str | None = None
    ) -> int:
        sessions = await self.list(user_id=user_id)
        count = 0
        for user_session in sessions:
            if user_session.id != keep_session_id and user_session.revoked_at is None:
                user_session.revoked_at = datetime.now(UTC)
                count += 1
        if count:
            await self.security_events.record(
                event_type=SecurityEventType.SESSION_REVOKED,
                user_id=user_id,
                metadata={"count": count, "scope": "other_sessions"},
            )
        await self.session.flush()
        return count
