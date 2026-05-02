from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import PermissionDeniedError
from app.models.application import Application
from app.models.enums import ApplicationEnvironment
from app.schemas.security import PolicyResult
from app.services.audit_log_service import AuditLogService
from app.services.role_service import RoleService

POLICIES = [
    {
        "key": "disabled_user_login_blocked",
        "description": "Disabled users cannot authenticate or refresh sessions.",
        "effect": "block",
    },
    {
        "key": "production_app_changes_require_admin",
        "description": "Production application changes require an owner or admin.",
        "effect": "block",
    },
    {
        "key": "role_management_requires_owner",
        "description": "Only organization owners can create roles or change permissions.",
        "effect": "block",
    },
    {
        "key": "revoked_api_keys_blocked",
        "description": "Revoked API keys cannot authenticate requests.",
        "effect": "block",
    },
    {
        "key": "failed_login_threshold_warning",
        "description": "Repeated failed login attempts are surfaced as a security warning.",
        "effect": "warn",
    },
    {
        "key": "verified_email_for_production_apps",
        "description": "Production app access can require verified email in hosted deployments.",
        "effect": "warn",
    },
]


class PolicyService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.audit_logs = AuditLogService(session)

    def list_policies(self) -> list[dict]:
        return POLICIES

    async def evaluate(
        self,
        *,
        actor_id: str,
        organization_id: str | None,
        action: str,
        application_id: str | None = None,
        context: dict | None = None,
    ) -> list[PolicyResult]:
        context = context or {}
        results: list[PolicyResult] = []
        allowed = True
        environment = context.get("environment")
        if application_id:
            app = await self.session.get(Application, application_id)
            if app is not None:
                environment = app.environment.value
                organization_id = app.organization_id
        if (
            action.startswith("application")
            and environment == ApplicationEnvironment.PRODUCTION.value
        ):
            is_admin = False
            if organization_id:
                is_admin = await RoleService(self.session).is_admin_or_owner(
                    user_id=actor_id,
                    organization_id=organization_id,
                )
            if not is_admin:
                allowed = False
                results.append(
                    PolicyResult(
                        allowed=False,
                        policy="production_app_changes_require_admin",
                        message="Production application changes require an admin or owner.",
                        severity="error",
                    )
                )
        if action.startswith("role") and organization_id:
            is_owner = await RoleService(self.session).is_admin_or_owner(
                user_id=actor_id, organization_id=organization_id
            )
            if not is_owner:
                allowed = False
                results.append(
                    PolicyResult(
                        allowed=False,
                        policy="role_management_requires_owner",
                        message="Role and permission changes are restricted to owners.",
                        severity="error",
                    )
                )
        if context.get("failed_login_count", 0) >= 5:
            results.append(
                PolicyResult(
                    allowed=True,
                    policy="failed_login_threshold_warning",
                    message="User has repeated failed logins and should be reviewed.",
                    severity="warning",
                )
            )
        if not results:
            results.append(
                PolicyResult(
                    allowed=True,
                    policy="baseline_access_policy",
                    message="No blocking identity policies matched this request.",
                )
            )
        if not allowed and organization_id:
            await self.audit_logs.record(
                action="policy_violation_created",
                actor_id=actor_id,
                organization_id=organization_id,
                target_type="policy",
                metadata={
                    "action": action,
                    "results": [item.model_dump() for item in results],
                },
            )
        return results

    async def ensure_allowed(
        self,
        *,
        actor_id: str,
        organization_id: str,
        action: str,
        application_id: str | None = None,
        context: dict | None = None,
    ) -> None:
        results = await self.evaluate(
            actor_id=actor_id,
            organization_id=organization_id,
            application_id=application_id,
            action=action,
            context=context,
        )
        if any(not result.allowed for result in results):
            raise PermissionDeniedError(results[0].message)
