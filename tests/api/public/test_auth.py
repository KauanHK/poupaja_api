"""Testes para endpoints de autenticação pública."""

import pytest
from unittest.mock import AsyncMock

from app.core.exceptions import InvalidCredentials
from app.main import app
from app.modules.auth.deps import get_auth_service
from app.modules.auth.schemas import LoginIn, Token


@pytest.mark.asyncio
async def test_login_success(client):
    """
    Deve retornar 200 e o token quando o service autentica com sucesso.
    """

    # Mock do AuthService
    service_mock = AsyncMock()

    # Mock do Token
    service_mock.login.return_value = Token(
        access_token="header.payload.signature",
        token_type="bearer",
        user_id=1,
    )

    # Override da dependência do AuthService
    app.dependency_overrides[get_auth_service] = lambda: service_mock

    payload = {
        "username": "test@test.com",
        "password": "123456",
    }

    response = await client.post("/public/auth/login", json=payload)

    assert response.status_code == 200
    assert response.json() == {
        "access_token": "header.payload.signature",
        "token_type": "bearer",
        "user_id": 1,
    }

    service_mock.login.assert_awaited_once_with(
        login_in=LoginIn(**payload)
    )


@pytest.mark.asyncio
async def test_login_invalid_credentials(client):
    service_mock = AsyncMock()

    service_mock.login.side_effect = InvalidCredentials("Invalid credentials")

    app.dependency_overrides[get_auth_service] = lambda: service_mock

    response = await client.post(
        "/public/auth/login",
        json={
            "username": "test@test.com",
            "password": "wrongggggg",
        },
    )

    assert response.status_code == 401
