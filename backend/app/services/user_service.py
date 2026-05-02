from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundError
from app.models.organization import OrganizationMember
from app.models.user import User
from app.services.audit_log_service import AuditLogService
from app.services.organization_service import OrganizationService
from app.services.role_service import RoleService


class UserService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.audit_logs = AuditLogService(session)

    async def list(
        self,
        *,
        actor_id: str,
        organization_id: str,
        limit: int = 50,
        offset: int = 0,
    ) -> list[User]:
        await RoleService(self.session).require_permission(
            user_id=actor_id,
            organization_id=organization_id,
            permission="users:read",
        )
        result = await self.session.execute(
            select(User)
            .join(OrganizationMember, OrganizationMember.user_id == User.id)
            .where(OrganizationMember.organization_id == organization_id)
            .order_by(User.created_at.desc())
            .limit(limit)
            .offset(offset)
        )
        return list(result.scalars().unique().all())

    async def get(
        self, *, actor_id: str, user_id: str, organization_id: str | None = None
    ) -> User:
        user = await self.session.get(User, user_id)
        if user is None:
            raise NotFoundError("User not found.")
        if organization_id is not None:
            await OrganizationService(self.session).require_member(
                user_id=actor_id, organization_id=organization_id
            )
        return user

    async def update(self, *, actor_id: str, user_id: str, data: dict) -> User:
        user = await self.get(actor_id=actor_id, user_id=user_id)
        if data.get("full_name") is not None:
            user.full_name = data["full_name"]
        if data.get("email_verified") is not None:
            user.email_verified = data["email_verified"]
        if data.get("is_active") is not None:
            user.is_active = data["is_active"]
        await self.audit_logs.record(
            action="user_updated",
            actor_id=actor_id,
            target_type="user",
            target_id=user.id,
        )
        await self.session.flush()
        return user

    async def set_active(self, *, actor_id: str, user_id: str, is_active: bool) -> User:
        user = await self.get(actor_id=actor_id, user_id=user_id)
        user.is_active = is_active
        await self.audit_logs.record(
            action="user_enabled" if is_active else "user_disabled",
            actor_id=actor_id,
            target_type="user",
            target_id=user.id,
        )
        await self.session.flush()
        return user
