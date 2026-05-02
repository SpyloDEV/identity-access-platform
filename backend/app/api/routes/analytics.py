from fastapi import APIRouter

from app.api.dependencies import CurrentUser, DbSession
from app.schemas.analytics import AnalyticsOverview
from app.services.analytics_service import AnalyticsService

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("/overview", response_model=AnalyticsOverview)
async def overview(_: CurrentUser, session: DbSession) -> AnalyticsOverview:
    return await AnalyticsService(session).overview()


@router.get("/logins")
async def logins(_: CurrentUser, session: DbSession) -> list[dict]:
    return await AnalyticsService(session).logins()


@router.get("/security-events")
async def security_events(_: CurrentUser, session: DbSession) -> list[dict]:
    return await AnalyticsService(session).security_events()
