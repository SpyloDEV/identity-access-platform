from fastapi import APIRouter, Query

from app.api.dependencies import CurrentUser, DbSession
from app.models.enums import SecurityEventType
from app.schemas.security import (
    PolicyEvaluateRequest,
    PolicyEvaluateResponse,
    SecurityEventRead,
)
from app.services.organization_service import OrganizationService
from app.services.policy_service import PolicyService
from app.services.security_event_service import SecurityEventService

router = APIRouter(prefix="/security", tags=["Security"])


@router.get("/events", response_model=list[SecurityEventRead])
async def list_security_events(
    session: DbSession,
    user: CurrentUser,
    event_type: SecurityEventType | None = Query(default=None),
    limit: int = Query(default=50, le=100),
    offset: int = Query(default=0, ge=0),
) -> list[SecurityEventRead]:
    organization_ids = await OrganizationService(session).organization_ids_for_user(
        user_id=user.id
    )
    return await SecurityEventService(session).list(
        organization_ids=organization_ids,
        event_type=event_type,
        limit=limit,
        offset=offset,
    )


@router.get("/policies")
async def list_policies(_: CurrentUser, session: DbSession) -> list[dict]:
    return PolicyService(session).list_policies()


@router.post("/policies/evaluate", response_model=PolicyEvaluateResponse)
async def evaluate_policy(
    payload: PolicyEvaluateRequest,
    session: DbSession,
    user: CurrentUser,
) -> PolicyEvaluateResponse:
    results = await PolicyService(session).evaluate(
        actor_id=user.id,
        organization_id=payload.organization_id,
        application_id=payload.application_id,
        action=payload.action,
        context=payload.context,
    )
    await session.commit()
    return PolicyEvaluateResponse(
        allowed=all(result.allowed for result in results),
        results=results,
    )
