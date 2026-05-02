from fastapi import APIRouter, status

from app.api.dependencies import CurrentUser, DbSession
from app.schemas.common import Message
from app.schemas.role import PermissionAssignment, RoleCreate, RoleRead, RoleUpdate
from app.services.role_service import RoleService

router = APIRouter(tags=["Roles"])


@router.post("/roles", response_model=RoleRead, status_code=status.HTTP_201_CREATED)
async def create_role(
    payload: RoleCreate, session: DbSession, user: CurrentUser
) -> RoleRead:
    role = await RoleService(session).create(
        actor_id=user.id, data=payload.model_dump()
    )
    await session.commit()
    return role


@router.get("/roles", response_model=list[RoleRead])
async def list_roles(
    organization_id: str, session: DbSession, user: CurrentUser
) -> list[RoleRead]:
    await RoleService(session).require_permission(
        user_id=user.id,
        organization_id=organization_id,
        permission="users:read",
    )
    return await RoleService(session).list(organization_id=organization_id)


@router.get("/roles/{role_id}", response_model=RoleRead)
async def get_role(role_id: str, session: DbSession, user: CurrentUser) -> RoleRead:
    role = await RoleService(session).get(role_id=role_id)
    await RoleService(session).require_permission(
        user_id=user.id,
        organization_id=role.organization_id,
        permission="users:read",
    )
    return role


@router.patch("/roles/{role_id}", response_model=RoleRead)
async def update_role(
    role_id: str,
    payload: RoleUpdate,
    session: DbSession,
    user: CurrentUser,
) -> RoleRead:
    role = await RoleService(session).update(
        actor_id=user.id,
        role_id=role_id,
        data=payload.model_dump(exclude_unset=True),
    )
    await session.commit()
    return role


@router.delete("/roles/{role_id}", response_model=Message)
async def delete_role(role_id: str, session: DbSession, user: CurrentUser) -> Message:
    await RoleService(session).delete(actor_id=user.id, role_id=role_id)
    await session.commit()
    return Message(message="Role deleted.")


@router.post("/roles/{role_id}/permissions", response_model=RoleRead)
async def add_permission(
    role_id: str,
    payload: PermissionAssignment,
    session: DbSession,
    user: CurrentUser,
) -> RoleRead:
    role = await RoleService(session).add_permission(
        actor_id=user.id,
        role_id=role_id,
        permission_code=payload.permission_code,
    )
    await session.commit()
    return role


@router.delete("/roles/{role_id}/permissions/{permission_id}", response_model=RoleRead)
async def remove_permission(
    role_id: str,
    permission_id: str,
    session: DbSession,
    user: CurrentUser,
) -> RoleRead:
    role = await RoleService(session).remove_permission(
        actor_id=user.id,
        role_id=role_id,
        permission_id=permission_id,
    )
    await session.commit()
    return role


@router.post("/users/{user_id}/roles/{role_id}", response_model=Message)
async def assign_role(
    user_id: str,
    role_id: str,
    organization_id: str,
    session: DbSession,
    user: CurrentUser,
) -> Message:
    await RoleService(session).assign_role(
        organization_id=organization_id,
        user_id=user_id,
        role_id=role_id,
        actor_id=user.id,
    )
    await session.commit()
    return Message(message="Role assigned.")


@router.delete("/users/{user_id}/roles/{role_id}", response_model=Message)
async def remove_role(
    user_id: str,
    role_id: str,
    session: DbSession,
    user: CurrentUser,
) -> Message:
    await RoleService(session).remove_user_role(
        actor_id=user.id,
        user_id=user_id,
        role_id=role_id,
    )
    await session.commit()
    return Message(message="Role removed.")
