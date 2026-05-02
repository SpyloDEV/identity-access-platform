from httpx import AsyncClient


async def test_register_login_refresh_logout_and_current_user(
    client: AsyncClient,
) -> None:
    register_response = await client.post(
        "/api/v1/auth/register",
        json={
            "email": "founder@example.com",
            "password": "SecurePass123!",
            "full_name": "Identity Founder",
        },
    )
    assert register_response.status_code == 201
    body = register_response.json()
    assert body["access_token"]
    assert body["refresh_token"]

    login_response = await client.post(
        "/api/v1/auth/login",
        json={"email": "founder@example.com", "password": "SecurePass123!"},
    )
    assert login_response.status_code == 200
    token = login_response.json()["access_token"]

    me_response = await client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert me_response.status_code == 200
    assert me_response.json()["email"] == "founder@example.com"

    refresh_response = await client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": login_response.json()["refresh_token"]},
    )
    assert refresh_response.status_code == 200
    assert (
        refresh_response.json()["refresh_token"]
        != login_response.json()["refresh_token"]
    )

    logout_response = await client.post(
        "/api/v1/auth/logout",
        headers={"Authorization": f"Bearer {token}"},
        json={"refresh_token": refresh_response.json()["refresh_token"]},
    )
    assert logout_response.status_code == 200


async def test_duplicate_registration_is_rejected(client: AsyncClient) -> None:
    payload = {
        "email": "founder@example.com",
        "password": "SecurePass123!",
        "full_name": "Founder",
    }
    assert (await client.post("/api/v1/auth/register", json=payload)).status_code == 201
    assert (await client.post("/api/v1/auth/register", json=payload)).status_code == 409


async def test_sessions_can_be_listed_and_revoked(client: AsyncClient) -> None:
    login = await client.post(
        "/api/v1/auth/register",
        json={"email": "session@example.com", "password": "SecurePass123!"},
    )
    headers = {"Authorization": f"Bearer {login.json()['access_token']}"}
    sessions = await client.get("/api/v1/sessions", headers=headers)
    assert sessions.status_code == 200
    assert len(sessions.json()) == 1

    revoke = await client.post(
        f"/api/v1/sessions/{sessions.json()[0]['id']}/revoke",
        headers=headers,
    )
    assert revoke.status_code == 200
    assert revoke.json()["revoked_at"] is not None
