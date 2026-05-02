from fastapi import APIRouter, Query

from app.api.dependencies import CurrentUser, DbSession
from app.schemas.oauth import (
    OAuthAuthorizeResponse,
    OAuthTokenRequest,
    OAuthTokenResponse,
    OAuthUserInfo,
)
from app.services.oauth_service import OAuthService

router = APIRouter(prefix="/oauth", tags=["OAuth Mock"])


@router.get("/authorize", response_model=OAuthAuthorizeResponse)
async def authorize(
    session: DbSession,
    user: CurrentUser,
    client_id: str = Query(...),
    redirect_uri: str = Query(...),
    scope: str = Query(default="openid profile email"),
    state: str | None = Query(default=None),
) -> OAuthAuthorizeResponse:
    code, redirect = await OAuthService(session).authorize(
        user=user,
        client_id=client_id,
        redirect_uri=redirect_uri,
        scope=scope,
        state=state,
    )
    await session.commit()
    return OAuthAuthorizeResponse(code=code, redirect_uri=redirect, state=state)


@router.post("/token", response_model=OAuthTokenResponse)
async def token(payload: OAuthTokenRequest, session: DbSession) -> OAuthTokenResponse:
    access_token, id_token, scope = await OAuthService(session).token(
        code=payload.code,
        client_id=payload.client_id,
        client_secret=payload.client_secret,
        redirect_uri=payload.redirect_uri,
    )
    await session.commit()
    return OAuthTokenResponse(access_token=access_token, id_token=id_token, scope=scope)


@router.get("/userinfo", response_model=OAuthUserInfo)
async def userinfo(user: CurrentUser) -> OAuthUserInfo:
    return OAuthUserInfo(
        sub=user.id,
        email=user.email,
        name=user.full_name,
        email_verified=user.email_verified,
    )
