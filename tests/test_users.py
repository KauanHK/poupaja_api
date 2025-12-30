from datetime import date, timedelta

import pytest
from httpx import HTTPStatusError
from faker import Faker

from app.schemas.user import UserCreate, UserRead, UserUpdate
from app.schemas.auth import LoginIn
from app.core.config import settings

from tests.api_clients import Auth, Users

fake = Faker('pt_BR')


@pytest.fixture
def users(client) -> Users:
    return Users(
        client=client,
        headers={
            'x-bot-secret': settings.BOT_API_SECRET,
        },
    )


@pytest.fixture
def user_create() -> UserCreate:
    return UserCreate(
        name=fake.name(),
        phone=fake.phone_number(),
        email=fake.email(),
        password=fake.password(length=10),
        expiration=(date.today() + timedelta(days=365)).isoformat(),
        is_premium=True,
    )


def test_update_user(
    auth: Auth,
    users: Users,
    user_create: UserCreate,
):
    
    response = auth.register(payload=user_create)
    response_data = response.json()

    user_response = UserRead.model_validate(response_data)
    user_update = UserUpdate(
        name='Updated Name',
        phone='1199999-9999',
        email='updated_email@example.com',
    )

    response = users.update(
        user_id=user_response.id,
        payload=user_update,
    )

    user_updated = UserRead.model_validate(response.json())
    assert user_updated.name == user_update.name
    assert user_updated.phone == user_update.phone
    assert user_updated.email == user_update.email
