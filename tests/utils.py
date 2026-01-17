from fastapi import status
from httpx import AsyncClient

from datetime import date
from typing import TypedDict

from faker import Faker

from app.modules.users.schemas import (
    UserRead,
    UserCreate,
)

from tests.api_clients.bot.auth_bot import AuthBot

fake = Faker("pt_BR")


class TransactionData(TypedDict):
    user_id: int
    type: str
    amount: str
    description: str
    transaction_date: str
