from fastapi import status
import pytest
from httpx import AsyncClient
from faker import Faker
from datetime import date

from app.schemas.user import UserCreate, UserRead
from app.core.config import settings

from tests.api_clients.bot import AuthBot

fake = Faker("pt_BR")


@pytest.mark.asyncio
async def test_bot_register(
    auth_bot: AuthBot,
):
    await auth_bot.register_random_user()


@pytest.mark.parametrize('is_premium', [True, False])
@pytest.mark.asyncio
async def test_login(client: AsyncClient, is_premium: bool):

    return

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
