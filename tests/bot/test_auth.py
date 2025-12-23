from fastapi import status
import pytest
from httpx import AsyncClient
from faker import Faker
from datetime import date
from typing import TypedDict

from app.core.config import settings

fake = Faker("pt_BR")


class UserData(TypedDict):
    name: str
    phone: str
    email: str
    password: str
    expiration: date


async def _bot_register_user(client: AsyncClient) -> UserData:
    
    user_data = UserData(
        name=fake.name(),
        phone=fake.phone_number(),
        email=fake.email(),
        password=fake.password(length=10),
        expiration=date(2035, 12, 31).isoformat()
    )
    response = await client.post(
        "bot/auth/register",
        headers={
            'x-bot-secret': settings.BOT_API_SECRET
        },
        json=user_data,
    )

    assert response.status_code == status.HTTP_201_CREATED, response.text
    data = response.json()
    assert data["phone"] == user_data["phone"]

    return user_data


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


@pytest.mark.asyncio
async def test_login(client: AsyncClient):

    user_data = await _bot_register_user(client)
    response = await client.post(
        '/auth/login',
        json={
            'username': user_data['phone'],
            'password': user_data['password'],
        }
    )
    assert response.status_code == 200, response.text
    token = response.json().get("access_token")
    assert token
