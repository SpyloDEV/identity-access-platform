from __future__ import annotations

from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundError, PermissionDeniedError
from app.core.security import generate_api_key, hash_secret
from app.models.api_key import ApiKey
from app.models.application import Application
from app.models.enums import ApiKeyStatus, SecurityEventType
from app.services.audit_log_service import AuditLogService
from app.services.organization_service import OrganizationService
from app.services.role_service import RoleService
from app.services.security_event_service import SecurityEventService


class ApiKeyService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.audit_logs = AuditLogService(session)
        self.security_events = SecurityEventService(session)

    async def create(self, *, user_id: str, data: dict) -> tuple[ApiKey, str]:
        organization_id = data["organization_id"]
        await RoleService(self.session).require_permission(
            user_id=user_id,
            organization_id=organization_id,
            permission="api_keys:manage",
        )
        app_id = data.get("application_id")
        if app_id:
            app = await self.session.get(Application, app_id)
            if app is None or app.organization_id != organization_id:
                raise PermissionDeniedError(
                    "Application belongs to another organization."
                )
        secret = generate_api_key()
        api_key = ApiKey(
            organization_id=organization_id,
            tenant_id=data.get("tenant_id"),
            application_id=app_id,
            created_by_id=user_id,
            name=data["name"],
            key_hash=hash_secret(secret),
            key_prefix=secret[:14],
            scopes=data.get("scopes") or [],
            permissions=data.get("permissions") or [],
        )
        self.session.add(api_key)
        await self.session.flush()
        await self.security_events.record(
            event_type=SecurityEventType.API_KEY_CREATED,
            organization_id=organization_id,
            user_id=user_id,
            metadata={"api_key_id": api_key.id},
        )
        await self.audit_logs.record(
            action="api_key_created",
            actor_id=user_id,
            organization_id=organization_id,
            target_type="api_key",
            target_id=api_key.id,
        )
        return api_key, secret

    async def list(
        self, *, user_id: str, organization_id: str | None = None
    ) -> list[ApiKey]:
        org_service = OrganizationService(self.session)
        organization_ids = (
            [organization_id]
            if organization_id
            else await org_service.organization_ids_for_user(user_id=user_id)
        )
        if organization_id:
            await org_service.require_member(
                user_id=user_id, organization_id=organization_id
            )
        result = await self.session.execute(
            select(ApiKey)
            .where(ApiKey.organization_id.in_(organization_ids))
            .order_by(ApiKey.created_at.desc())
        )
        return list(result.scalars().all())

    async def get(self, *, user_id: str, api_key_id: str) -> ApiKey:
        api_key = await self.session.get(ApiKey, api_key_id)
        if api_key is None:
            raise NotFoundError("API key not found.")
        await OrganizationService(self.session).require_member(
            user_id=user_id, organization_id=api_key.organization_id
        )
        return api_key

    async def revoke(self, *, user_id: str, api_key_id: str) -> ApiKey:
        api_key = await self.get(user_id=user_id, api_key_id=api_key_id)
        await RoleService(self.session).require_permission(
            user_id=user_id,
            organization_id=api_key.organization_id,
            permission="api_keys:manage",
        )
        api_key.status = ApiKeyStatus.REVOKED
        api_key.revoked_at = datetime.now(UTC)
        await self.security_events.record(
            event_type=SecurityEventType.API_KEY_REVOKED,
            organization_id=api_key.organization_id,
            user_id=user_id,
            metadata={"api_key_id": api_key.id},
        )
        await self.audit_logs.record(
            action="api_key_revoked",
            actor_id=user_id,
            organization_id=api_key.organization_id,
            target_type="api_key",
            target_id=api_key.id,
        )
        await self.session.flush()
        return api_key

    async def rotate(self, *, user_id: str, api_key_id: str) -> tuple[ApiKey, str]:
        api_key = await self.get(user_id=user_id, api_key_id=api_key_id)
        await RoleService(self.session).require_permission(
            user_id=user_id,
            organization_id=api_key.organization_id,
            permission="api_keys:manage",
        )
        secret = generate_api_key()
        api_key.key_hash = hash_secret(secret)
        api_key.key_prefix = secret[:14]
        api_key.status = ApiKeyStatus.ACTIVE
        api_key.revoked_at = None
        await self.audit_logs.record(
            action="api_key_rotated",
            actor_id=user_id,
            organization_id=api_key.organization_id,
            target_type="api_key",
            target_id=api_key.id,
        )
        await self.session.flush()
        return api_key, secret

    async def authenticate(self, *, secret: str) -> ApiKey | None:
        result = await self.session.execute(
            select(ApiKey).where(
                ApiKey.key_hash == hash_secret(secret),
                ApiKey.status == ApiKeyStatus.ACTIVE,
            )
        )
        api_key = result.scalar_one_or_none()
        if api_key is not None:
            api_key.last_used_at = datetime.now(UTC)
            await self.session.flush()
        return api_key
