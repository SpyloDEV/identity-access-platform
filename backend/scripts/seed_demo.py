import asyncio
from datetime import UTC, datetime, timedelta

from app.core.security import hash_password, hash_secret
from app.db.session import AsyncSessionLocal
from app.models.api_key import ApiKey
from app.models.application import Application
from app.models.audit_log import AuditLog
from app.models.enums import (
    ApplicationEnvironment,
    ApplicationStatus,
    OrganizationRole,
    SecurityEventType,
)
from app.models.organization import OrganizationMember, Tenant
from app.models.security_event import SecurityEvent
from app.models.session import UserSession
from app.models.user import User
from app.services.organization_service import OrganizationService


async def main() -> None:
    async with AsyncSessionLocal() as session:
        owner = User(
            email="owner@identity.local",
            full_name="Demo Owner",
            hashed_password=hash_password("DemoPass123!"),
            email_verified=True,
        )
        admin = User(
            email="admin@identity.local",
            full_name="Security Admin",
            hashed_password=hash_password("DemoPass123!"),
            email_verified=True,
        )
        developer = User(
            email="developer@identity.local",
            full_name="Platform Developer",
            hashed_password=hash_password("DemoPass123!"),
            email_verified=True,
        )
        viewer = User(
            email="viewer@identity.local",
            full_name="Read Only Viewer",
            hashed_password=hash_password("DemoPass123!"),
            email_verified=True,
        )
        session.add_all([owner, admin, developer, viewer])
        await session.flush()

        organization = await OrganizationService(session).create(
            user_id=owner.id,
            name="Acme Identity Platform",
        )
        tenant = Tenant(
            organization_id=organization.id,
            name="Enterprise EU Tenant",
            slug="enterprise-eu",
            region="eu-central",
        )
        session.add(tenant)
        await session.flush()
        session.add_all(
            [
                OrganizationMember(
                    organization_id=organization.id,
                    user_id=admin.id,
                    role=OrganizationRole.ADMIN,
                ),
                OrganizationMember(
                    organization_id=organization.id,
                    user_id=developer.id,
                    role=OrganizationRole.DEVELOPER,
                ),
                OrganizationMember(
                    organization_id=organization.id,
                    user_id=viewer.id,
                    role=OrganizationRole.VIEWER,
                ),
            ]
        )
        await session.flush()

        dashboard = Application(
            organization_id=organization.id,
            tenant_id=tenant.id,
            created_by_id=owner.id,
            name="Admin Dashboard",
            slug="admin-dashboard",
            environment=ApplicationEnvironment.PRODUCTION,
            client_id="app_demo_dashboard",
            client_secret_hash=hash_secret("appsec_demo_dashboard"),
            redirect_urls=["https://dashboard.example.com/callback"],
            allowed_origins=["https://dashboard.example.com"],
            status=ApplicationStatus.ACTIVE,
        )
        api = Application(
            organization_id=organization.id,
            tenant_id=tenant.id,
            created_by_id=admin.id,
            name="Customer API",
            slug="customer-api",
            environment=ApplicationEnvironment.STAGING,
            client_id="app_demo_customer_api",
            client_secret_hash=hash_secret("appsec_demo_customer_api"),
            redirect_urls=["https://api.example.com/oauth/callback"],
            allowed_origins=["https://api.example.com"],
            status=ApplicationStatus.ACTIVE,
        )
        session.add_all([dashboard, api])
        await session.flush()

        session.add(
            ApiKey(
                organization_id=organization.id,
                tenant_id=tenant.id,
                application_id=dashboard.id,
                created_by_id=owner.id,
                name="Production SDK Key",
                key_hash=hash_secret("iap_demo_secret_key"),
                key_prefix="iap_demo_sec",
                scopes=["auth:read", "users:read"],
                permissions=["users:read", "security_events:read"],
            )
        )
        now = datetime.now(UTC)
        session.add_all(
            [
                UserSession(
                    user_id=owner.id,
                    device_name="Chrome on Windows",
                    ip_address="127.0.0.1",
                    user_agent="Mozilla/5.0",
                    country="DE",
                    last_seen_at=now,
                    expires_at=now + timedelta(days=30),
                ),
                SecurityEvent(
                    organization_id=organization.id,
                    user_id=owner.id,
                    event_type=SecurityEventType.LOGIN_SUCCESS,
                    metadata_json={"application": "admin-dashboard"},
                ),
                AuditLog(
                    organization_id=organization.id,
                    actor_id=owner.id,
                    action="application_created",
                    target_type="application",
                    target_id=dashboard.id,
                    metadata_json={"environment": "production"},
                ),
            ]
        )
        await session.commit()
        print("Seeded demo identity platform data.")


if __name__ == "__main__":
    asyncio.run(main())
