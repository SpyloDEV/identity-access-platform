from fastapi import APIRouter, Query, status

from app.api.dependencies import CurrentUser, DbSession
from app.schemas.application import (
    ApplicationCreate,
    ApplicationCreated,
    ApplicationRead,
    ApplicationUpdate,
)
from app.schemas.common import Message
from app.services.application_service import ApplicationService

router = APIRouter(prefix="/applications", tags=["Applications"])


@router.post("", response_model=ApplicationCreated, status_code=status.HTTP_201_CREATED)
async def create_application(
    payload: ApplicationCreate,
    session: DbSession,
    user: CurrentUser,
) -> ApplicationCreated:
    app, secret = await ApplicationService(session).create(
        actor_id=user.id,
        data=payload.model_dump(),
    )
    await session.commit()
    await session.refresh(app)
    return ApplicationCreated(
        **ApplicationRead.model_validate(app).model_dump(),
        client_secret=secret,
    )


@router.get("", response_model=list[ApplicationRead])
async def list_applications(
    session: DbSession,
    user: CurrentUser,
    organization_id: str | None = Query(default=None),
) -> list[ApplicationRead]:
    return await ApplicationService(session).list(
        user_id=user.id, organization_id=organization_id
    )


@router.get("/{application_id}", response_model=ApplicationRead)
async def get_application(
    application_id: str,
    session: DbSession,
    user: CurrentUser,
) -> ApplicationRead:
    return await ApplicationService(session).get(
        user_id=user.id, application_id=application_id
    )


@router.patch("/{application_id}", response_model=ApplicationRead)
async def update_application(
    application_id: str,
    payload: ApplicationUpdate,
    session: DbSession,
    user: CurrentUser,
) -> ApplicationRead:
    app = await ApplicationService(session).update(
        actor_id=user.id,
        application_id=application_id,
        data=payload.model_dump(exclude_unset=True),
    )
    await session.commit()
    await session.refresh(app)
    return app


@router.delete("/{application_id}", response_model=Message)
async def delete_application(
    application_id: str,
    session: DbSession,
    user: CurrentUser,
) -> Message:
    await ApplicationService(session).delete(
        actor_id=user.id, application_id=application_id
    )
    await session.commit()
    return Message(message="Application deactivated.")
