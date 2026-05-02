from fastapi import APIRouter, status

from app.api.dependencies import CurrentUser, DbSession
from app.schemas.organization import (
    OrganizationCreate,
    OrganizationRead,
    OrganizationUpdate,
)
from app.services.organization_service import OrganizationService

router = APIRouter(prefix="/organizations", tags=["Organizations"])


@router.post("", response_model=OrganizationRead, status_code=status.HTTP_201_CREATED)
async def create_organization(
    payload: OrganizationCreate,
    session: DbSession,
    user: CurrentUser,
) -> OrganizationRead:
    organization = await OrganizationService(session).create(
        user_id=user.id, name=payload.name
    )
    await session.commit()
    await session.refresh(organization)
    return organization


@router.get("", response_model=list[OrganizationRead])
async def list_organizations(
    session: DbSession, user: CurrentUser
) -> list[OrganizationRead]:
    return await OrganizationService(session).list(user_id=user.id)


@router.get("/{organization_id}", response_model=OrganizationRead)
async def get_organization(
    organization_id: str,
    session: DbSession,
    user: CurrentUser,
) -> OrganizationRead:
    return await OrganizationService(session).get(
        user_id=user.id, organization_id=organization_id
    )


@router.patch("/{organization_id}", response_model=OrganizationRead)
async def update_organization(
    organization_id: str,
    payload: OrganizationUpdate,
    session: DbSession,
    user: CurrentUser,
) -> OrganizationRead:
    organization = await OrganizationService(session).update(
        user_id=user.id,
        organization_id=organization_id,
        data=payload.model_dump(exclude_unset=True),
    )
    await session.commit()
    await session.refresh(organization)
    return organization
