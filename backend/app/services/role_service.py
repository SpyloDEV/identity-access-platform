from __future__ import annotations

from sqlalchemy import and_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.exceptions import ConflictError, NotFoundError, PermissionDeniedError
from app.core.permissions import ROLE_PERMISSIONS
from app.models.enums import OrganizationRole, SecurityEventType
from app.models.organization import OrganizationMember
from app.models.role import Permission, Role, UserRoleAssignment
from app.services.audit_log_service import AuditLogService
from app.services.permission_service import PermissionService
from app.services.security_event_service import SecurityEventService


class RoleService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.permissions = PermissionService(session)
        self.audit_logs = AuditLogService(session)
        self.security_events = SecurityEventService(session)

    async def ensure_default_roles(
        self, *, organization_id: str, owner_user_id: str
    ) -> None:
        permissions = await self.permissions.ensure_defaults()
        by_code = {permission.code: permission for permission in permissions}
        for name, permission_codes in ROLE_PERMISSIONS.items():
            existing = await self._get_by_name(
                organization_id=organization_id, name=name
            )
            if existing is None:
                role = Role(
                    organization_id=organization_id,
                    name=name,
                    description=f"Default {name} role for identity platform tenants.",
                )
                role.permissions = [by_code[code] for code in sorted(permission_codes)]
                self.session.add(role)
                await self.session.flush()
        owner_role = await self._get_by_name(
            organization_id=organization_id, name="owner"
        )
        if owner_role is not None:
            await self.assign_role(
                organization_id=organization_id,
                user_id=owner_user_id,
                role_id=owner_role.id,
                actor_id=owner_user_id,
                record_audit=False,
            )

    async def _get_by_name(self, *, organization_id: str, name: str) -> Role | None:
        result = await self.session.execute(
            select(Role)
            .options(selectinload(Role.permissions))
            .where(Role.organization_id == organization_id, Role.name == name)
        )
        return result.scalar_one_or_none()

    async def _load_role(self, role_id: str) -> Role:
        result = await self.session.execute(
            select(Role)
            .options(selectinload(Role.permissions))
            .where(Role.id == role_id)
        )
        role = result.scalar_one_or_none()
        if role is None:
            raise NotFoundError("Role not found.")
        return role

    async def list(self, *, organization_id: str) -> list[Role]:
        result = await self.session.execute(
            select(Role)
            .options(selectinload(Role.permissions))
            .where(Role.organization_id == organization_id)
            .order_by(Role.name)
        )
        return list(result.scalars().unique().all())

    async def get(self, *, role_id: str) -> Role:
        return await self._load_role(role_id)

    async def create(self, *, actor_id: str, data: dict) -> Role:
        await self.require_manage_roles(actor_id, data["organization_id"])
        if await self._get_by_name(
            organization_id=data["organization_id"], name=data["name"]
        ):
            raise ConflictError(
                "A role with this name already exists in the organization."
            )
        await self.permissions.ensure_defaults()
        role = Role(
            organization_id=data["organization_id"],
            name=data["name"],
            description=data.get("description"),
        )
        permission_objects: list[Permission] = []
        for code in data.get("permissions", []):
            permission = await self.permissions.get_by_code(code)
            if permission is None:
                raise NotFoundError(f"Permission {code} not found.")
            permission_objects.append(permission)
        role.permissions = permission_objects
        self.session.add(role)
        await self.session.flush()
        await self.audit_logs.record(
            action="role_created",
            actor_id=actor_id,
            organization_id=role.organization_id,
            target_type="role",
            target_id=role.id,
        )
        return role

    async def update(self, *, actor_id: str, role_id: str, data: dict) -> Role:
        role = await self._load_role(role_id)
        await self.require_manage_roles(actor_id, role.organization_id)
        if data.get("name") is not None:
            role.name = data["name"]
        if "description" in data:
            role.description = data["description"]
        await self.audit_logs.record(
            action="role_updated",
            actor_id=actor_id,
            organization_id=role.organization_id,
            target_type="role",
            target_id=role.id,
        )
        await self.session.flush()
        return role

    async def delete(self, *, actor_id: str, role_id: str) -> None:
        role = await self._load_role(role_id)
        await self.require_manage_roles(actor_id, role.organization_id)
        if role.name in ROLE_PERMISSIONS:
            raise PermissionDeniedError("Default platform roles cannot be deleted.")
        await self.session.delete(role)
        await self.audit_logs.record(
            action="role_deleted",
            actor_id=actor_id,
            organization_id=role.organization_id,
            target_type="role",
            target_id=role.id,
        )

    async def add_permission(
        self, *, actor_id: str, role_id: str, permission_code: str
    ) -> Role:
        role = await self._load_role(role_id)
        await self.require_manage_roles(actor_id, role.organization_id)
        permission = await self.permissions.get_by_code(permission_code)
        if permission is None:
            raise NotFoundError("Permission not found.")
        if permission not in role.permissions:
            role.permissions.append(permission)
        await self.security_events.record(
            event_type=SecurityEventType.PERMISSION_CHANGED,
            organization_id=role.organization_id,
            user_id=actor_id,
            metadata={"role_id": role.id, "permission": permission_code},
        )
        await self.audit_logs.record(
            action="role_updated",
            actor_id=actor_id,
            organization_id=role.organization_id,
            target_type="role",
            target_id=role.id,
        )
        await self.session.flush()
        return role

    async def remove_permission(
        self, *, actor_id: str, role_id: str, permission_id: str
    ) -> Role:
        role = await self._load_role(role_id)
        await self.require_manage_roles(actor_id, role.organization_id)
        role.permissions = [
            permission
            for permission in role.permissions
            if permission.id != permission_id
        ]
        await self.session.flush()
        return role

    async def assign_role(
        self,
        *,
        organization_id: str,
        user_id: str,
        role_id: str,
        actor_id: str,
        record_audit: bool = True,
    ) -> UserRoleAssignment:
        if record_audit:
            await self.require_manage_roles(actor_id, organization_id)
        role = await self._load_role(role_id)
        if role.organization_id != organization_id:
            raise PermissionDeniedError("Role belongs to another organization.")
        membership_result = await self.session.execute(
            select(OrganizationMember).where(
                OrganizationMember.organization_id == organization_id,
                OrganizationMember.user_id == user_id,
            )
        )
        if membership_result.scalar_one_or_none() is None:
            self.session.add(
                OrganizationMember(
                    organization_id=organization_id,
                    user_id=user_id,
                    role=OrganizationRole.VIEWER,
                )
            )
            await self.session.flush()
        existing = await self.session.execute(
            select(UserRoleAssignment).where(
                UserRoleAssignment.organization_id == organization_id,
                UserRoleAssignment.user_id == user_id,
                UserRoleAssignment.role_id == role_id,
            )
        )
        assignment = existing.scalar_one_or_none()
        if assignment is None:
            assignment = UserRoleAssignment(
                organization_id=organization_id,
                user_id=user_id,
                role_id=role_id,
            )
            self.session.add(assignment)
            await self.session.flush()
        if record_audit:
            await self.security_events.record(
                event_type=SecurityEventType.ROLE_ASSIGNED,
                organization_id=organization_id,
                user_id=user_id,
                metadata={"role_id": role_id, "assigned_by": actor_id},
            )
            await self.audit_logs.record(
                action="user_role_changed",
                actor_id=actor_id,
                organization_id=organization_id,
                target_type="user",
                target_id=user_id,
                metadata={"role_id": role_id},
            )
        return assignment

    async def remove_user_role(
        self, *, actor_id: str, user_id: str, role_id: str
    ) -> None:
        role = await self._load_role(role_id)
        await self.require_manage_roles(actor_id, role.organization_id)
        result = await self.session.execute(
            select(UserRoleAssignment).where(
                UserRoleAssignment.user_id == user_id,
                UserRoleAssignment.role_id == role_id,
            )
        )
        assignment = result.scalar_one_or_none()
        if assignment is not None:
            await self.session.delete(assignment)
            await self.audit_logs.record(
                action="user_role_changed",
                actor_id=actor_id,
                organization_id=role.organization_id,
                target_type="user",
                target_id=user_id,
                metadata={"role_id": role_id, "removed": True},
            )

    async def user_permissions(self, *, user_id: str, organization_id: str) -> set[str]:
        result = await self.session.execute(
            select(Role)
            .join(UserRoleAssignment, UserRoleAssignment.role_id == Role.id)
            .options(selectinload(Role.permissions))
            .where(
                UserRoleAssignment.user_id == user_id,
                UserRoleAssignment.organization_id == organization_id,
            )
        )
        permissions: set[str] = set()
        for role in result.scalars().unique().all():
            permissions.update(permission.code for permission in role.permissions)
        return permissions

    async def user_has_permission(
        self, *, user_id: str, organization_id: str, permission: str
    ) -> bool:
        return permission in await self.user_permissions(
            user_id=user_id, organization_id=organization_id
        )

    async def require_permission(
        self, *, user_id: str, organization_id: str, permission: str
    ) -> None:
        if not await self.user_has_permission(
            user_id=user_id, organization_id=organization_id, permission=permission
        ):
            raise PermissionDeniedError(f"Missing required permission: {permission}.")

    async def require_manage_roles(self, user_id: str, organization_id: str) -> None:
        member = await self.session.execute(
            select(OrganizationMember).where(
                and_(
                    OrganizationMember.user_id == user_id,
                    OrganizationMember.organization_id == organization_id,
                )
            )
        )
        membership = member.scalar_one_or_none()
        if membership is None or membership.role != OrganizationRole.OWNER:
            raise PermissionDeniedError("Only organization owners can manage roles.")

    async def is_admin_or_owner(self, *, user_id: str, organization_id: str) -> bool:
        result = await self.session.execute(
            select(OrganizationMember).where(
                OrganizationMember.user_id == user_id,
                OrganizationMember.organization_id == organization_id,
            )
        )
        membership = result.scalar_one_or_none()
        return membership is not None and membership.role in {
            OrganizationRole.OWNER,
            OrganizationRole.ADMIN,
        }
