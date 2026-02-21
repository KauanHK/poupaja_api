"""Testes para endpoints de autenticação interna."""

from datetime import datetime, timezone

from httpx import AsyncClient
import pytest
from unittest.mock import AsyncMock

from app.core.config import settings
from app.core.exceptions import AlreadyExists
from app.main import app
from app.modules.users.schemas import UserCreate, UserRead
from app.modules.auth.deps import get_auth_service


@pytest.mark.asyncio
async def test_register_success(client: AsyncClient):
    """
    Deve criar usuário e retornar 201.
    """

    service_mock = AsyncMock()

    service_mock.register.return_value = UserRead(
        id=1,
        name="test",
        email="test@test.com",
        phone="999999999",
        is_active=True,
        is_admin=False,
        is_verified=False,
        is_premium=True,
        expiration=datetime.now(timezone.utc),
        created_at=datetime.now(timezone.utc),
        updated_at=datetime.now(timezone.utc),
    )

    app.dependency_overrides[get_auth_service] = lambda: service_mock

    payload = {
        "name": "test",
        "email": "test@test.com",
        "phone": "999999999",
        "password": "123456",
        "doc_type": "cpf",
        "doc_number": "12345678900",
        "is_admin": False,
        "is_active": True,
        "plan": "Poupa Já -  Assistente Financeiro -  Anual - Premium",
    }

    response = await client.post(
        "/internal/auth/register",
        headers={"Authorization": f"Bearer {settings.BOT_API_SECRET}"},
        json=payload,
    )

    assert response.status_code == 201

    service_mock.register.assert_awaited_once_with(data=UserCreate(**payload))


@pytest.mark.asyncio
async def test_register_user_already_exists(client: AsyncClient):

    service_mock = AsyncMock()
    service_mock.register.side_effect = AlreadyExists("User exists")
    app.dependency_overrides[get_auth_service] = lambda: service_mock

    user_data = {
        "name": "test",
        "email": "test@test.com",
        "phone": "999999999",
        "password": "123456",
        "doc_type": "cpf",
        "doc_number": "12345678900",
        "is_admin": False,
        "is_active": True,
        "plan": "Poupa Já -  Assistente Financeiro -  Anual - Premium",
    }

    response = await client.post(
        "/internal/auth/register",
        headers={"Authorization": f"Bearer {settings.BOT_API_SECRET}"},
        json=user_data,
    )

    assert response.status_code == 409
