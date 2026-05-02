from __future__ import annotations

from datetime import UTC, datetime, timedelta

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.exceptions import AuthenticationError, ConflictError, NotFoundError
from app.core.security import (
    create_access_token,
    generate_refresh_token,
    hash_password,
    hash_secret,
    verify_password,
)
from app.models.enums import SecurityEventType, SecuritySeverity
from app.models.session import RefreshToken, UserSession
from app.models.user import User
from app.repositories.users import UserRepository
from app.services.audit_log_service import AuditLogService
from app.services.security_event_service import SecurityEventService


class AuthService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.users = UserRepository(session)
        self.audit_logs = AuditLogService(session)
        self.security_events = SecurityEventService(session)

    async def register(
        self,
        *,
        email: str,
        password: str,
        full_name: str | None,
    ) -> User:
        if await self.users.get_by_email(email) is not None:
            raise ConflictError("A user with this email already exists.")
        user = await self.users.create(
            email=email,
            hashed_password=hash_password(password),
            full_name=full_name,
        )
        await self.audit_logs.record(
            action="user_registered",
            actor_id=user.id,
            target_type="user",
            target_id=user.id,
        )
        return user

    async def authenticate(
        self,
        *,
        email: str,
        password: str,
        ip_address: str | None = None,
        user_agent: str | None = None,
    ) -> User:
        user = await self.users.get_by_email(email)
        if user is None or not verify_password(password, user.hashed_password):
            if user is not None:
                user.failed_login_count += 1
                await self.security_events.record(
                    event_type=SecurityEventType.LOGIN_FAILED,
                    severity=SecuritySeverity.WARNING,
                    user_id=user.id,
                    ip_address=ip_address,
                    user_agent=user_agent,
                )
            raise AuthenticationError("Invalid email or password.")
        if not user.is_active:
            raise AuthenticationError("This user account is disabled.")
        user.failed_login_count = 0
        user.last_login_at = datetime.now(UTC)
        await self.security_events.record(
            event_type=SecurityEventType.LOGIN_SUCCESS,
            user_id=user.id,
            ip_address=ip_address,
            user_agent=user_agent,
        )
        return user

    async def issue_token_pair(
        self,
        *,
        user: User,
        device_name: str | None = "Browser",
        ip_address: str | None = None,
        user_agent: str | None = None,
        session_id: str | None = None,
    ) -> tuple[str, str]:
        settings = get_settings()
        now = datetime.now(UTC)
        expires_at = now + timedelta(days=settings.refresh_token_expire_days)
        if session_id is None:
            user_session = UserSession(
                user_id=user.id,
                device_name=device_name,
                ip_address=ip_address,
                user_agent=user_agent,
                country="DE" if ip_address in {"127.0.0.1", None} else "Unknown",
                last_seen_at=now,
                expires_at=expires_at,
            )
            self.session.add(user_session)
            await self.session.flush()
            session_id = user_session.id
        refresh_secret = generate_refresh_token()
        token_hash = hash_secret(refresh_secret)
        refresh = RefreshToken(
            user_id=user.id,
            session_id=session_id,
            token_hash=token_hash,
            expires_at=expires_at,
        )
        self.session.add(refresh)
        await self.session.flush()
        access_token = create_access_token(
            subject=user.id,
            extra_claims={"session_id": session_id},
        )
        return access_token, refresh_secret

    async def refresh(self, *, refresh_token: str) -> tuple[User, str, str]:
        token_hash = hash_secret(refresh_token)
        result = await self.session.execute(
            select(RefreshToken).where(RefreshToken.token_hash == token_hash)
        )
        token = result.scalar_one_or_none()
        if token is None or token.revoked_at is not None:
            raise AuthenticationError("Invalid refresh token.")
        expires_at = token.expires_at
        if expires_at.tzinfo is None:
            expires_at = expires_at.replace(tzinfo=UTC)
        if expires_at < datetime.now(UTC):
            raise AuthenticationError("Refresh token expired.")
        user = await self.users.get_by_id(token.user_id)
        if user is None or not user.is_active:
            raise AuthenticationError("User not found or disabled.")
        token.revoked_at = datetime.now(UTC)
        access_token, new_refresh = await self.issue_token_pair(
            user=user,
            session_id=token.session_id,
        )
        token.replaced_by_hash = hash_secret(new_refresh)
        return user, access_token, new_refresh

    async def logout(self, *, user_id: str, refresh_token: str | None = None) -> None:
        now = datetime.now(UTC)
        if refresh_token:
            result = await self.session.execute(
                select(RefreshToken).where(
                    RefreshToken.token_hash == hash_secret(refresh_token)
                )
            )
            token = result.scalar_one_or_none()
            if token is not None and token.user_id == user_id:
                token.revoked_at = now
        await self.security_events.record(
            event_type=SecurityEventType.LOGOUT,
            user_id=user_id,
        )

    async def request_password_reset(self, *, email: str) -> None:
        user = await self.users.get_by_email(email)
        await self.security_events.record(
            event_type=SecurityEventType.PASSWORD_RESET_REQUESTED,
            user_id=user.id if user else None,
            metadata={"delivery": "mock_email"},
        )

    async def confirm_password_reset(self, *, token: str, new_password: str) -> None:
        user = await self.users.get_by_email(token)
        if user is None:
            raise NotFoundError(
                "Password reset token is a mock token containing the email."
            )
        user.hashed_password = hash_password(new_password)

    async def verify_email(self, *, user: User, token: str) -> User:
        if token not in {"demo-verify-token", user.email}:
            raise AuthenticationError("Invalid verification token.")
        user.email_verified = True
        await self.session.flush()
        return user
