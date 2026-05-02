from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundError, PermissionDeniedError
from app.models.enums import OrganizationRole
from app.models.organization import Organization, OrganizationMember, Tenant
from app.services.audit_log_service import AuditLogService
from app.services.role_service import RoleService
from app.utils.slug import slugify


class OrganizationService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.audit_logs = AuditLogService(session)

    async def _unique_slug(self, base: str) -> str:
        slug = slugify(base)
        candidate = slug
        counter = 2
        while True:
            result = await self.session.execute(
                select(Organization).where(Organization.slug == candidate)
            )
            if result.scalar_one_or_none() is None:
                return candidate
            candidate = f"{slug}-{counter}"
            counter += 1

    async def create(self, *, user_id: str, name: str) -> Organization:
        organization = Organization(
            name=name,
            slug=await self._unique_slug(name),
            created_by_id=user_id,
        )
        self.session.add(organization)
        await self.session.flush()
        tenant = Tenant(
            organization_id=organization.id,
            name="Default Tenant",
            slug="default",
            region="eu-central",
        )
        member = OrganizationMember(
            organization_id=organization.id,
            user_id=user_id,
            role=OrganizationRole.OWNER,
        )
        self.session.add_all([tenant, member])
        await self.session.flush()
        await RoleService(self.session).ensure_default_roles(
            organization_id=organization.id,
            owner_user_id=user_id,
        )
        await self.audit_logs.record(
            action="organization_created",
            actor_id=user_id,
            organization_id=organization.id,
            target_type="organization",
            target_id=organization.id,
        )
        return organization

    async def list(self, *, user_id: str) -> list[Organization]:
        result = await self.session.execute(
            select(Organization)
            .join(
                OrganizationMember,
                OrganizationMember.organization_id == Organization.id,
            )
            .where(OrganizationMember.user_id == user_id)
            .order_by(Organization.name)
        )
        return list(result.scalars().unique().all())

    async def get(self, *, user_id: str, organization_id: str) -> Organization:
        await self.require_member(user_id=user_id, organization_id=organization_id)
        organization = await self.session.get(Organization, organization_id)
        if organization is None:
            raise NotFoundError("Organization not found.")
        return organization

    async def update(
        self, *, user_id: str, organization_id: str, data: dict
    ) -> Organization:
        organization = await self.get(user_id=user_id, organization_id=organization_id)
        if not await RoleService(self.session).is_admin_or_owner(
            user_id=user_id, organization_id=organization_id
        ):
            raise PermissionDeniedError(
                "Only admins and owners can update organizations."
            )
        if data.get("name"):
            organization.name = data["name"]
        await self.audit_logs.record(
            action="organization_updated",
            actor_id=user_id,
            organization_id=organization.id,
            target_type="organization",
            target_id=organization.id,
        )
        await self.session.flush()
        return organization

    async def require_member(
        self, *, user_id: str, organization_id: str
    ) -> OrganizationMember:
        result = await self.session.execute(
            select(OrganizationMember).where(
                OrganizationMember.user_id == user_id,
                OrganizationMember.organization_id == organization_id,
            )
        )
        membership = result.scalar_one_or_none()
        if membership is None:
            raise PermissionDeniedError("You do not have access to this organization.")
        return membership

    async def organization_ids_for_user(self, *, user_id: str) -> list[str]:
        result = await self.session.execute(
            select(OrganizationMember.organization_id).where(
                OrganizationMember.user_id == user_id
            )
        )
        return [row[0] for row in result.all()]

    async def default_tenant(self, *, organization_id: str) -> Tenant:
        result = await self.session.execute(
            select(Tenant)
            .where(Tenant.organization_id == organization_id)
            .order_by(Tenant.created_at)
        )
        tenant = result.scalars().first()
        if tenant is None:
            raise NotFoundError("Tenant not found.")
        return tenant
