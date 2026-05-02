from fastapi import APIRouter, Query

from app.api.dependencies import CurrentUser, DbSession
from app.schemas.user import UserRead, UserUpdate
from app.services.user_service import UserService

router = APIRouter(prefix="/users", tags=["Users"])


@router.get("", response_model=list[UserRead])
async def list_users(
    session: DbSession,
    user: CurrentUser,
    organization_id: str = Query(...),
    limit: int = Query(default=50, le=100),
    offset: int = Query(default=0, ge=0),
) -> list[UserRead]:
    return await UserService(session).list(
        actor_id=user.id,
        organization_id=organization_id,
        limit=limit,
        offset=offset,
    )


@router.get("/{user_id}", response_model=UserRead)
async def get_user(user_id: str, session: DbSession, user: CurrentUser) -> UserRead:
    return await UserService(session).get(actor_id=user.id, user_id=user_id)


@router.patch("/{user_id}", response_model=UserRead)
async def update_user(
    user_id: str,
    payload: UserUpdate,
    session: DbSession,
    user: CurrentUser,
) -> UserRead:
    updated = await UserService(session).update(
        actor_id=user.id,
        user_id=user_id,
        data=payload.model_dump(exclude_unset=True),
    )
    await session.commit()
    await session.refresh(updated)
    return updated


@router.post("/{user_id}/disable", response_model=UserRead)
async def disable_user(user_id: str, session: DbSession, user: CurrentUser) -> UserRead:
    updated = await UserService(session).set_active(
        actor_id=user.id,
        user_id=user_id,
        is_active=False,
    )
    await session.commit()
    await session.refresh(updated)
    return updated


@router.post("/{user_id}/enable", response_model=UserRead)
async def enable_user(user_id: str, session: DbSession, user: CurrentUser) -> UserRead:
    updated = await UserService(session).set_active(
        actor_id=user.id,
        user_id=user_id,
        is_active=True,
    )
    await session.commit()
    await session.refresh(updated)
    return updated
