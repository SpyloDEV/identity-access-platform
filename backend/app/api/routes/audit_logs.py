from fastapi import APIRouter, Query

from app.api.dependencies import CurrentUser, DbSession
from app.schemas.audit_log import AuditLogRead
from app.services.audit_log_service import AuditLogService
from app.services.organization_service import OrganizationService

router = APIRouter(prefix="/audit-logs", tags=["Audit Logs"])


@router.get("", response_model=list[AuditLogRead])
async def list_audit_logs(
    session: DbSession,
    user: CurrentUser,
    action: str | None = Query(default=None),
    limit: int = Query(default=50, le=100),
    offset: int = Query(default=0, ge=0),
) -> list[AuditLogRead]:
    organization_ids = await OrganizationService(session).organization_ids_for_user(
        user_id=user.id
    )
    return await AuditLogService(session).list(
        organization_ids=organization_ids,
        action=action,
        limit=limit,
        offset=offset,
    )
