from fastapi import status
from httpx import AsyncClient

from datetime import date
from typing import TypedDict

from faker import Faker

from app.schemas.user import (
    UserRead,
    UserCreate,
)

fake = Faker("pt_BR")


class TransactionData(TypedDict):
    user_id: int
    type: str
    amount: str
    description: str
    transaction_date: str


async def bot_register_user(client: AsyncClient, headers: dict) -> UserRead:
    """Registra um usuário através do bot."""
    
    user_data = UserCreate(
        name=fake.name(),
        phone=fake.phone_number(),
        email=fake.email(),
        password=fake.password(length=10),
        expiration=date(2035, 12, 31).isoformat()
    )

    response = await client.post(
        "bot/auth/register",
        headers=headers,
        json=user_data.model_dump(mode='json'),
    )

    assert response.status_code == status.HTTP_201_CREATED, response.text
    
    user = UserRead.model_validate(response.json())
    
    assert user.phone == user_data.phone

    return user
