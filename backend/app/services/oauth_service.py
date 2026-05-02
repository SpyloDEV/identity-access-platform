from __future__ import annotations

from datetime import UTC, datetime, timedelta
from urllib.parse import urlencode

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AuthenticationError, PermissionDeniedError
from app.core.security import create_access_token, generate_oauth_code, hash_secret
from app.models.enums import ApplicationStatus
from app.models.oauth import OAuthAuthorizationCode
from app.models.user import User
from app.services.application_service import ApplicationService
from app.services.audit_log_service import AuditLogService


class OAuthService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.audit_logs = AuditLogService(session)

    async def authorize(
        self,
        *,
        user: User,
        client_id: str,
        redirect_uri: str,
        scope: str,
        state: str | None,
    ) -> tuple[str, str]:
        app = await ApplicationService(self.session).get_by_client_id(
            client_id=client_id
        )
        if app is None or app.status != ApplicationStatus.ACTIVE:
            raise AuthenticationError("Unknown OAuth client.")
        if redirect_uri not in app.redirect_urls:
            raise PermissionDeniedError(
                "Redirect URI is not registered for this application."
            )
        code = generate_oauth_code()
        auth_code = OAuthAuthorizationCode(
            application_id=app.id,
            user_id=user.id,
            code_hash=hash_secret(code),
            redirect_uri=redirect_uri,
            scopes=[item for item in scope.split(" ") if item]
            or ["openid", "profile", "email"],
            expires_at=datetime.now(UTC) + timedelta(minutes=10),
        )
        self.session.add(auth_code)
        await self.session.flush()
        query = {"code": code}
        if state:
            query["state"] = state
        return code, f"{redirect_uri}?{urlencode(query)}"

    async def token(
        self,
        *,
        code: str,
        client_id: str,
        client_secret: str,
        redirect_uri: str,
    ) -> tuple[str, str, str]:
        app = await ApplicationService(self.session).get_by_client_id(
            client_id=client_id
        )
        if app is None or app.client_secret_hash != hash_secret(client_secret):
            raise AuthenticationError("Invalid OAuth client credentials.")
        result = await self.session.execute(
            select(OAuthAuthorizationCode).where(
                OAuthAuthorizationCode.code_hash == hash_secret(code),
                OAuthAuthorizationCode.application_id == app.id,
            )
        )
        auth_code = result.scalar_one_or_none()
        if auth_code is None or auth_code.used_at is not None:
            raise AuthenticationError("Invalid authorization code.")
        if auth_code.redirect_uri != redirect_uri:
            raise PermissionDeniedError("Redirect URI mismatch.")
        expires_at = auth_code.expires_at
        if expires_at.tzinfo is None:
            expires_at = expires_at.replace(tzinfo=UTC)
        if expires_at < datetime.now(UTC):
            raise AuthenticationError("Authorization code expired.")
        auth_code.used_at = datetime.now(UTC)
        scope = " ".join(auth_code.scopes)
        access_token = create_access_token(
            subject=auth_code.user_id,
            extra_claims={"client_id": app.client_id, "scope": scope},
        )
        id_token = create_access_token(
            subject=auth_code.user_id,
            extra_claims={"aud": app.client_id, "scope": scope},
        )
        await self.audit_logs.record(
            action="oauth_token_exchanged",
            actor_id=auth_code.user_id,
            organization_id=app.organization_id,
            target_type="application",
            target_id=app.id,
        )
        await self.session.flush()
        return access_token, id_token, scope
