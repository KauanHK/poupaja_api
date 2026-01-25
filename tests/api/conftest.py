"""
Conftest para testes de API.
"""

from datetime import timedelta, datetime
from typing import AsyncGenerator

from faker import Faker
from httpx import ASGITransport, AsyncClient
import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.db.session import get_db
from app.main import app
from app.modules.users.schemas import UserCreate
from tests.api_clients import (
    Auth,
    Users,
    Categories,
    Transactions,
    Payments,
)


@pytest.fixture
async def client(db_session: AsyncSession) -> AsyncGenerator[AsyncClient, None]:
    """
    Cliente HTTP async para testes.
    Usa a mesma sessão do db_session (com rollback).
    """

    async def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
        follow_redirects=True,
    ) as ac:
        yield ac

    app.dependency_overrides.clear()


@pytest.fixture
async def test_user(client: AsyncClient) -> dict:
    """
    Cria um usuário de teste e retorna seus dados com token.
    """
    # Cria usuário usando bot secret
    auth_client = Auth(client=client, headers={"x-bot-secret": settings.BOT_API_SECRET})

    user_data = UserCreate(
        username="Test User",
        phone="11999999999",
        email=f"test_{datetime.now().timestamp()}@example.com",
        password="SecurePass123!",
        expiration=(datetime.today() + timedelta(days=365)),
        is_premium=True,
    )

    # Registra usuário
    register_response = await auth_client.register(payload=user_data)
    user = register_response.json()

    # Ativa o usuário
    users_client = Users(
        client=client, headers={"x-bot-secret": settings.BOT_API_SECRET}
    )
    await users_client.activate(user_id=user["id"])

    # Faz login para pegar token
    login_response = await auth_client.login(
        payload={
            "username": user_data.email,
            "password": user_data.password,
        }
    )
    token_data = login_response.json()

    return {
        "id": user["id"],
        "email": user_data.email,
        "password": user_data.password,
        "token": token_data["access_token"],
        "token_type": token_data.get("token_type", "bearer"),
    }


@pytest.fixture
async def admin_user(client: AsyncClient) -> dict:
    """
    Retorna dados do usuário admin com token.
    """
    auth_client = Auth(client=client, headers={"x-bot-secret": settings.BOT_API_SECRET})

    # Faz login como admin
    login_response = await auth_client.login(
        payload={
            "username": settings.FIRST_ADMIN_EMAIL,
            "password": settings.FIRST_ADMIN_PASSWORD,
        }
    )
    token_data = login_response.json()

    return {
        "email": settings.FIRST_ADMIN_EMAIL,
        "token": token_data["access_token"],
        "token_type": token_data.get("token_type", "bearer"),
        "is_admin": True,
    }


@pytest.fixture
def user_headers(test_user: dict) -> dict:
    """Headers com token JWT de usuário comum."""
    return {"Authorization": f"{test_user['token_type']} {test_user['token']}"}


@pytest.fixture
def admin_headers(admin_user: dict) -> dict:
    """Headers com token JWT de admin."""
    return {"Authorization": f"{admin_user['token_type']} {admin_user['token']}"}


@pytest.fixture
def auth(client: AsyncClient) -> Auth:
    """Client de autenticação com bot secret."""
    return Auth(client=client, headers={"x-bot-secret": settings.BOT_API_SECRET})


@pytest.fixture
def users(client: AsyncClient) -> Users:
    """Client de usuários com bot secret."""
    return Users(client=client, headers={"x-bot-secret": settings.BOT_API_SECRET})


@pytest.fixture
def categories(client: AsyncClient) -> Categories:
    """Client de categorias com bot secret."""
    return Categories(client=client, headers={"x-bot-secret": settings.BOT_API_SECRET})


@pytest.fixture
def transactions(client: AsyncClient) -> Transactions:
    """Client de transações com bot secret."""
    return Transactions(
        client=client, headers={"x-bot-secret": settings.BOT_API_SECRET}
    )


@pytest.fixture
def auth_as_user(client: AsyncClient, user_headers: dict) -> Auth:
    """Client de autenticação com token de usuário."""
    return Auth(client=client, headers=user_headers)


@pytest.fixture
def users_as_user(client: AsyncClient, user_headers: dict) -> Users:
    """Client de usuários com token de usuário."""
    return Users(client=client, headers=user_headers)


@pytest.fixture
def categories_as_user(client: AsyncClient, user_headers: dict) -> Categories:
    """Client de categorias com token de usuário."""
    return Categories(client=client, headers=user_headers)


@pytest.fixture
def transactions_as_user(client: AsyncClient, user_headers: dict) -> Transactions:
    """Client de transações com token de usuário."""
    return Transactions(client=client, headers=user_headers)


@pytest.fixture
def payments(client: AsyncClient, bot_headers: dict) -> Payments:
    """Client de pagamentos com bot secret."""
    return Payments(client=client, headers=bot_headers)


@pytest.fixture
def payments_as_user(client: AsyncClient, user_headers: dict) -> Payments:
    """Client de pagamentos com token de usuário."""
    return Payments(client=client, headers=user_headers)


@pytest.fixture
def users_as_admin(client: AsyncClient, admin_headers: dict) -> Users:
    """Client de usuários com token de admin."""
    return Users(client=client, headers=admin_headers)


@pytest.fixture
def categories_as_admin(client: AsyncClient, admin_headers: dict) -> Categories:
    """Client de categorias com token de admin."""
    return Categories(client=client, headers=admin_headers)


@pytest.fixture(scope="session")
def fake() -> Faker:
    """
    Instância do Faker para gerar dados.
    Scope session para reutilizar.
    """
    Faker.seed(12345)
    return Faker("pt_BR")


@pytest.fixture
def user_create(fake: Faker) -> UserCreate:
    """Dados válidos para criar usuário."""
    return UserCreate(
        username=fake.name(),
        phone=fake.cellphone_number()[4:],
        email=fake.email(),
        password=fake.password(length=10),
        expiration=(datetime.today() + timedelta(days=365)),
        is_premium=True,
    )


@pytest.fixture
def bot_headers() -> dict:
    """Headers com bot secret para testes."""
    return {"x-bot-secret": settings.BOT_API_SECRET}
