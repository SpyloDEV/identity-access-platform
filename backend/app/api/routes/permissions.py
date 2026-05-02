from fastapi import APIRouter

from app.api.dependencies import CurrentUser, DbSession
from app.schemas.role import PermissionRead
from app.services.permission_service import PermissionService

router = APIRouter(prefix="/permissions", tags=["Permissions"])


@router.get("", response_model=list[PermissionRead])
async def list_permissions(_: CurrentUser, session: DbSession) -> list[PermissionRead]:
    return await PermissionService(session).list()
