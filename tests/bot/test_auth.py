from fastapi import status
import pytest
from httpx import AsyncClient
from faker import Faker
from datetime import date

from app.schemas.user import UserCreate, UserRead
from app.core.config import settings

fake = Faker("pt_BR")


async def _bot_register_user(
    client: AsyncClient,
    is_premium: bool = False,
) -> UserCreate:
    
    user_create = UserCreate(
        name=fake.name(),
        phone=fake.phone_number(),
        email=fake.email(),
        password=fake.password(length=10),
        expiration=date(2035, 12, 31).isoformat(),
        is_premium=is_premium,
    )

    response = await client.post(
        "bot/auth/register",
        headers={
            'x-bot-secret': settings.BOT_API_SECRET
        },
        json=user_create.model_dump(mode='json'),
    )

    assert response.status_code == status.HTTP_201_CREATED, response.text

    user_data = response.json()
    user = UserRead.model_validate(user_data)
    assert user.phone == user_create.phone

    return user_create


@pytest.mark.asyncio
async def test_admin_user_creation(client: AsyncClient):
    
    # Verifica se o usuário admin existe
    response = await client.post(
        '/auth/login',
        json={
            'username': settings.FIRST_ADMIN_EMAIL,
            'password': settings.FIRST_ADMIN_PASSWORD,
        }
    )
    assert response.status_code == 200, response.text
    token = response.json().get("access_token")
    assert token


@pytest.mark.asyncio
async def test_register_login_get_me(client: AsyncClient):
    await _bot_register_user(client)


@pytest.mark.parametrize('is_premium', [True, False])
@pytest.mark.asyncio
async def test_login(client: AsyncClient, is_premium: bool):

    user_create = await _bot_register_user(client, is_premium=is_premium)

    response = await client.post(
        '/auth/login',
        json={
            'username': user_create.email,
            'password': user_create.password,
        }
    )

    if not is_premium:
        assert response.status_code == 403, response.text
        return
    
    assert response.status_code == 200, response.text
    token = response.json().get("access_token")
    assert token
