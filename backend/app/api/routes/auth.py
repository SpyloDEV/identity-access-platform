from fastapi import APIRouter, Request, status

from app.api.dependencies import CurrentUser, DbSession
from app.schemas.auth import (
    AuthResponse,
    EmailVerifyRequest,
    LoginRequest,
    LogoutRequest,
    PasswordResetConfirm,
    PasswordResetRequest,
    RefreshRequest,
    RegisterRequest,
)
from app.schemas.common import Message
from app.schemas.user import UserRead
from app.services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post(
    "/register", response_model=AuthResponse, status_code=status.HTTP_201_CREATED
)
async def register(
    payload: RegisterRequest,
    request: Request,
    session: DbSession,
) -> AuthResponse:
    service = AuthService(session)
    user = await service.register(
        email=payload.email,
        password=payload.password,
        full_name=payload.full_name,
    )
    access_token, refresh_token = await service.issue_token_pair(
        user=user,
        device_name="Browser",
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent"),
    )
    await session.commit()
    await session.refresh(user)
    return AuthResponse(
        access_token=access_token, refresh_token=refresh_token, user=user
    )


@router.post("/login", response_model=AuthResponse)
async def login(
    payload: LoginRequest,
    request: Request,
    session: DbSession,
) -> AuthResponse:
    service = AuthService(session)
    user = await service.authenticate(
        email=payload.email,
        password=payload.password,
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent"),
    )
    access_token, refresh_token = await service.issue_token_pair(
        user=user,
        device_name=payload.device_name,
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent"),
    )
    await session.commit()
    await session.refresh(user)
    return AuthResponse(
        access_token=access_token, refresh_token=refresh_token, user=user
    )


@router.post("/refresh", response_model=AuthResponse)
async def refresh(payload: RefreshRequest, session: DbSession) -> AuthResponse:
    user, access_token, refresh_token = await AuthService(session).refresh(
        refresh_token=payload.refresh_token
    )
    await session.commit()
    await session.refresh(user)
    return AuthResponse(
        access_token=access_token, refresh_token=refresh_token, user=user
    )


@router.post("/logout", response_model=Message)
async def logout(
    payload: LogoutRequest,
    user: CurrentUser,
    session: DbSession,
) -> Message:
    await AuthService(session).logout(
        user_id=user.id, refresh_token=payload.refresh_token
    )
    await session.commit()
    return Message(message="Logged out and refresh token revoked if provided.")


@router.get("/me", response_model=UserRead)
async def current_user(user: CurrentUser) -> UserRead:
    return user


@router.post("/password-reset/request", response_model=Message)
async def password_reset_request(
    payload: PasswordResetRequest,
    session: DbSession,
) -> Message:
    await AuthService(session).request_password_reset(email=payload.email)
    await session.commit()
    return Message(message="If the account exists, a mock reset email was queued.")


@router.post("/password-reset/confirm", response_model=Message)
async def password_reset_confirm(
    payload: PasswordResetConfirm,
    session: DbSession,
) -> Message:
    await AuthService(session).confirm_password_reset(
        token=payload.token,
        new_password=payload.new_password,
    )
    await session.commit()
    return Message(message="Password updated.")


@router.post("/email/verify", response_model=UserRead)
async def verify_email(
    payload: EmailVerifyRequest,
    user: CurrentUser,
    session: DbSession,
) -> UserRead:
    updated = await AuthService(session).verify_email(user=user, token=payload.token)
    await session.commit()
    await session.refresh(updated)
    return updated
