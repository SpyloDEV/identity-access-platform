from httpx import AsyncClient

from tests.conftest import create_application, create_organization


async def test_organization_application_and_tenant_isolation(
    client: AsyncClient,
    auth_headers: dict[str, str],
) -> None:
    organization = await create_organization(client, auth_headers)
    app = await create_application(client, auth_headers, organization["id"])
    assert app["client_id"].startswith("app_")
    assert app["client_secret"].startswith("appsec_")

    other = await client.post(
        "/api/v1/auth/register",
        json={"email": "other@example.com", "password": "SecurePass123!"},
    )
    other_headers = {"Authorization": f"Bearer {other.json()['access_token']}"}
    forbidden = await client.get(
        f"/api/v1/applications/{app['id']}", headers=other_headers
    )
    assert forbidden.status_code == 403


async def test_rbac_role_assignment_grants_permissions(
    client: AsyncClient,
    auth_headers: dict[str, str],
) -> None:
    organization = await create_organization(client, auth_headers)
    support_user = await client.post(
        "/api/v1/auth/register",
        json={"email": "support@example.com", "password": "SecurePass123!"},
    )

    role = await client.post(
        "/api/v1/roles",
        headers=auth_headers,
        json={
            "organization_id": organization["id"],
            "name": "support-analyst",
            "description": "Reads users and sessions.",
            "permissions": ["users:read", "sessions:manage"],
        },
    )
    assert role.status_code == 201, role.text
    assignment = await client.post(
        f"/api/v1/users/{support_user.json()['user']['id']}/roles/{role.json()['id']}",
        headers=auth_headers,
        params={"organization_id": organization["id"]},
    )
    assert assignment.status_code == 200

    support_headers = {"Authorization": f"Bearer {support_user.json()['access_token']}"}
    users = await client.get(
        "/api/v1/users",
        headers=support_headers,
        params={"organization_id": organization["id"]},
    )
    assert users.status_code == 200
    assert {item["email"] for item in users.json()} >= {
        "owner@example.com",
        "support@example.com",
    }


async def test_api_key_creation_rotation_and_revocation(
    client: AsyncClient,
    auth_headers: dict[str, str],
) -> None:
    organization = await create_organization(client, auth_headers)
    app = await create_application(client, auth_headers, organization["id"])
    created = await client.post(
        "/api/v1/api-keys",
        headers=auth_headers,
        json={
            "organization_id": organization["id"],
            "application_id": app["id"],
            "name": "Production SDK",
            "scopes": ["auth:read"],
            "permissions": ["users:read"],
        },
    )
    assert created.status_code == 201, created.text
    old_secret = created.json()["secret"]

    rotated = await client.patch(
        f"/api/v1/api-keys/{created.json()['id']}/rotate",
        headers=auth_headers,
    )
    assert rotated.status_code == 200
    assert rotated.json()["secret"] != old_secret

    revoked = await client.patch(
        f"/api/v1/api-keys/{created.json()['id']}/revoke",
        headers=auth_headers,
    )
    assert revoked.status_code == 200
    assert revoked.json()["status"] == "revoked"


async def test_oauth_mock_authorize_token_and_userinfo(
    client: AsyncClient,
    auth_headers: dict[str, str],
) -> None:
    organization = await create_organization(client, auth_headers)
    app = await create_application(client, auth_headers, organization["id"])
    authorize = await client.get(
        "/api/v1/oauth/authorize",
        headers=auth_headers,
        params={
            "client_id": app["client_id"],
            "redirect_uri": "https://app.example.com/callback",
            "scope": "openid profile email",
            "state": "abc123",
        },
    )
    assert authorize.status_code == 200, authorize.text
    assert "code=" in authorize.json()["redirect_uri"]

    token = await client.post(
        "/api/v1/oauth/token",
        json={
            "code": authorize.json()["code"],
            "client_id": app["client_id"],
            "client_secret": app["client_secret"],
            "redirect_uri": "https://app.example.com/callback",
        },
    )
    assert token.status_code == 200, token.text

    userinfo = await client.get(
        "/api/v1/oauth/userinfo",
        headers={"Authorization": f"Bearer {token.json()['access_token']}"},
    )
    assert userinfo.status_code == 200
    assert userinfo.json()["email"] == "owner@example.com"


async def test_policy_security_audit_and_analytics_endpoints(
    client: AsyncClient,
    auth_headers: dict[str, str],
) -> None:
    organization = await create_organization(client, auth_headers)
    policies = await client.get("/api/v1/security/policies", headers=auth_headers)
    assert policies.status_code == 200
    assert any(
        policy["key"] == "production_app_changes_require_admin"
        for policy in policies.json()
    )

    evaluated = await client.post(
        "/api/v1/security/policies/evaluate",
        headers=auth_headers,
        json={
            "organization_id": organization["id"],
            "action": "application:create",
            "context": {"environment": "production"},
        },
    )
    assert evaluated.status_code == 200
    assert evaluated.json()["allowed"] is True

    events = await client.get("/api/v1/security/events", headers=auth_headers)
    assert events.status_code == 200
    audit_logs = await client.get("/api/v1/audit-logs", headers=auth_headers)
    assert audit_logs.status_code == 200
    assert any(log["action"] == "organization_created" for log in audit_logs.json())

    analytics = await client.get("/api/v1/analytics/overview", headers=auth_headers)
    assert analytics.status_code == 200
    assert analytics.json()["total_users"] >= 1
