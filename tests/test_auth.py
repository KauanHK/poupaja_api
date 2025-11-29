import pytest


@pytest.mark.anyio
async def test_register_login_get_me(client):
    # Register
    r = await client.post(
        "/auth/register",
        json={"name": "Test User", "phone": "11999999999", "email": "t@example.com", "password": "123456"},
    )
    assert r.status_code == 200, r.text
    data = r.json()
    assert data["phone"] == "11999999999"

    # Login
    r2 = await client.post("/auth/login", json={"username": "11999999999", "password": "123456"})
    assert r2.status_code == 200, r2.text
    token = r2.json().get("access_token")
    assert token

    # Get current user
    headers = {"Authorization": f"Bearer Bearer {token}"}
    r3 = await client.get("/users/me", headers=headers)
    assert r3.status_code == 200, r3.text
    assert r3.json()["phone"] == "11999999999"
