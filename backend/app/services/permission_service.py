from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.permissions import OWNER_PERMISSIONS
from app.models.role import Permission

PERMISSION_DESCRIPTIONS = {
    "users:read": "Read users and team membership.",
    "users:write": "Update users and lifecycle state.",
    "roles:manage": "Create roles and assign permissions.",
    "apps:manage": "Manage registered applications and OAuth clients.",
    "api_keys:manage": "Create, rotate, and revoke API keys.",
    "audit_logs:read": "Read administrative audit logs.",
    "security_events:read": "Read security events and policy signals.",
    "sessions:manage": "Inspect and revoke user sessions.",
    "analytics:read": "Read identity and access analytics.",
}


class PermissionService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def ensure_defaults(self) -> list[Permission]:
        result = await self.session.execute(select(Permission))
        existing = {
            permission.code: permission for permission in result.scalars().all()
        }
        for code in sorted(OWNER_PERMISSIONS):
            if code not in existing:
                permission = Permission(
                    code=code,
                    description=PERMISSION_DESCRIPTIONS.get(code, code),
                )
                self.session.add(permission)
                existing[code] = permission
        await self.session.flush()
        return [existing[code] for code in sorted(OWNER_PERMISSIONS)]

    async def list(self) -> list[Permission]:
        await self.ensure_defaults()
        result = await self.session.execute(
            select(Permission).order_by(Permission.code)
        )
        return list(result.scalars().all())

    async def get_by_code(self, code: str) -> Permission | None:
        await self.ensure_defaults()
        result = await self.session.execute(
            select(Permission).where(Permission.code == code)
        )
        return result.scalar_one_or_none()
