from __future__ import annotations

from secrets import token_urlsafe

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundError, PermissionDeniedError
from app.core.security import generate_client_secret, hash_secret
from app.models.application import Application
from app.models.enums import ApplicationEnvironment, ApplicationStatus
from app.models.organization import Tenant
from app.services.audit_log_service import AuditLogService
from app.services.organization_service import OrganizationService
from app.services.policy_service import PolicyService
from app.services.role_service import RoleService
from app.utils.slug import slugify


class ApplicationService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.audit_logs = AuditLogService(session)

    async def _unique_slug(
        self, *, organization_id: str, name: str, preferred: str | None
    ) -> str:
        slug = slugify(preferred or name)
        candidate = slug
        counter = 2
        while True:
            result = await self.session.execute(
                select(Application).where(
                    Application.organization_id == organization_id,
                    Application.slug == candidate,
                )
            )
            if result.scalar_one_or_none() is None:
                return candidate
            candidate = f"{slug}-{counter}"
            counter += 1

    async def create(self, *, actor_id: str, data: dict) -> tuple[Application, str]:
        organization_id = data["organization_id"]
        await OrganizationService(self.session).require_member(
            user_id=actor_id, organization_id=organization_id
        )
        await RoleService(self.session).require_permission(
            user_id=actor_id,
            organization_id=organization_id,
            permission="apps:manage",
        )
        await PolicyService(self.session).ensure_allowed(
            actor_id=actor_id,
            organization_id=organization_id,
            action="application:create",
            context={"environment": data.get("environment")},
        )
        tenant_id = data.get("tenant_id")
        if tenant_id is None:
            tenant = await OrganizationService(self.session).default_tenant(
                organization_id=organization_id
            )
            tenant_id = tenant.id
        else:
            tenant = await self.session.get(Tenant, tenant_id)
            if tenant is None or tenant.organization_id != organization_id:
                raise PermissionDeniedError("Tenant belongs to another organization.")
        secret = generate_client_secret()
        app = Application(
            organization_id=organization_id,
            tenant_id=tenant_id,
            created_by_id=actor_id,
            name=data["name"],
            slug=await self._unique_slug(
                organization_id=organization_id,
                name=data["name"],
                preferred=data.get("slug"),
            ),
            environment=data.get("environment", ApplicationEnvironment.DEVELOPMENT),
            client_id=f"app_{token_urlsafe(12)}",
            client_secret_hash=hash_secret(secret),
            redirect_urls=data.get("redirect_urls") or [],
            allowed_origins=data.get("allowed_origins") or [],
        )
        self.session.add(app)
        await self.session.flush()
        await self.audit_logs.record(
            action="application_created",
            actor_id=actor_id,
            organization_id=organization_id,
            target_type="application",
            target_id=app.id,
            metadata={"environment": app.environment.value},
        )
        return app, secret

    async def list(
        self, *, user_id: str, organization_id: str | None = None
    ) -> list[Application]:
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
            select(Application)
            .where(Application.organization_id.in_(organization_ids))
            .order_by(Application.created_at.desc())
        )
        return list(result.scalars().all())

    async def get(self, *, user_id: str, application_id: str) -> Application:
        app = await self.session.get(Application, application_id)
        if app is None:
            raise NotFoundError("Application not found.")
        await OrganizationService(self.session).require_member(
            user_id=user_id, organization_id=app.organization_id
        )
        return app

    async def get_by_client_id(self, *, client_id: str) -> Application | None:
        result = await self.session.execute(
            select(Application).where(Application.client_id == client_id)
        )
        return result.scalar_one_or_none()

    async def update(
        self, *, actor_id: str, application_id: str, data: dict
    ) -> Application:
        app = await self.get(user_id=actor_id, application_id=application_id)
        await RoleService(self.session).require_permission(
            user_id=actor_id,
            organization_id=app.organization_id,
            permission="apps:manage",
        )
        await PolicyService(self.session).ensure_allowed(
            actor_id=actor_id,
            organization_id=app.organization_id,
            application_id=app.id,
            action="application:update",
            context={"environment": app.environment.value},
        )
        for field in ["name", "redirect_urls", "allowed_origins", "status"]:
            if field in data and data[field] is not None:
                setattr(app, field, data[field])
        await self.audit_logs.record(
            action="application_updated",
            actor_id=actor_id,
            organization_id=app.organization_id,
            target_type="application",
            target_id=app.id,
        )
        await self.session.flush()
        return app

    async def delete(self, *, actor_id: str, application_id: str) -> None:
        app = await self.get(user_id=actor_id, application_id=application_id)
        if not await RoleService(self.session).is_admin_or_owner(
            user_id=actor_id, organization_id=app.organization_id
        ):
            raise PermissionDeniedError(
                "Only admins and owners can delete applications."
            )
        app.status = ApplicationStatus.INACTIVE
        await self.audit_logs.record(
            action="application_updated",
            actor_id=actor_id,
            organization_id=app.organization_id,
            target_type="application",
            target_id=app.id,
            metadata={"status": "inactive"},
        )
