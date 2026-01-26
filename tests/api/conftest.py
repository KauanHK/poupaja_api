"""
Conftest para testes de API.
"""

from datetime import datetime
from typing import AsyncGenerator

from faker import Faker
from httpx import ASGITransport, AsyncClient
import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.modules.auth.schemas import LoginIn
from app.db.session import get_db
from app.main import app
from app.modules.users.schemas import UserCreate
from tests.api_clients import (
    Auth,
    Users,
    Categories,
    Transactions,
    Payments,
    ScheduledPayments,
)
from tests.api_clients import ScheduledPayments

__all__ = [
    "Auth",
    "Users",
    "Categories",
    "Transactions",
    "Payments",
    "ScheduledPayments",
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
async def test_user_premium(client: AsyncClient) -> dict:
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
        is_active=True,
        plan="Poupa Já - Assistente Financeiro - Mensal - Premium",
    )

    # Registra usuário
    register_response = await auth_client.register(payload=user_data)
    user = register_response.json()

    # Faz login para pegar token
    login_response = await auth_client.login(
        payload=LoginIn(
            username=user_data.email,
            password=user_data.password,
        )
    )

    assert login_response.status_code == 200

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
    auth_client = Auth(
        client=client,
        headers={"x-bot-secret": settings.BOT_API_SECRET},
    )

    # Faz login como admin
    login_response = await auth_client.login(
        payload=LoginIn(
            username=settings.FIRST_ADMIN_EMAIL,
            password=settings.FIRST_ADMIN_PASSWORD,
        )
    )
    token_data = login_response.json()
    assert login_response.status_code == 200

    return {
        "email": settings.FIRST_ADMIN_EMAIL,
        "token": token_data["access_token"],
        "token_type": token_data.get("token_type", "bearer"),
        "is_admin": True,
    }


@pytest.fixture
def user_headers(test_user_premium: dict) -> dict:
    """Headers com token JWT de usuário comum."""
    return {
        "Authorization": f"{test_user_premium['token_type']} {test_user_premium['token']}"
    }


@pytest.fixture
def admin_headers(admin_user: dict) -> dict:
    """Headers com token JWT de admin."""
    return {"Authorization": f"{admin_user['token_type']} {admin_user['token']}"}


@pytest.fixture
def bot_headers() -> dict:
    """Headers com bot secret para testes."""
    return {"x-bot-secret": settings.BOT_API_SECRET}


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


    @pytest.fixture
    def scheduled_payments(client: AsyncClient) -> ScheduledPayments:
        """Client de pagamentos agendados com bot secret."""
        return ScheduledPayments(
            client=client, headers={"x-bot-secret": settings.BOT_API_SECRET}
        )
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
def scheduled_payments_as_user(
    client: AsyncClient, user_headers: dict
) -> ScheduledPayments:
    """Client de pagamentos agendados com token de usuário."""
    return ScheduledPayments(client=client, headers=user_headers)


@pytest.fixture
def users_as_admin(client: AsyncClient, admin_headers: dict) -> Users:
    """Client de usuários com token de admin."""
    return Users(client=client, headers=admin_headers)


@pytest.fixture
def categories_as_admin(client: AsyncClient, admin_headers: dict) -> Categories:
    """Client de categorias com token de admin."""
    return Categories(client=client, headers=admin_headers)


@pytest.fixture
def scheduled_payments(client: AsyncClient) -> ScheduledPayments:
    """Client de pagamentos agendados com bot secret."""
    return ScheduledPayments(
        client=client, headers={"x-bot-secret": settings.BOT_API_SECRET}
    )


@pytest.fixture
def scheduled_payments_as_user(
    client: AsyncClient, user_headers: dict
) -> ScheduledPayments:
    """Client de pagamentos agendados com token de usuário."""
    return ScheduledPayments(client=client, headers=user_headers)


@pytest.fixture
def scheduled_payments_as_admin(
    client: AsyncClient, admin_headers: dict
) -> ScheduledPayments:
    """Client de pagamentos agendados com token de admin."""
    return ScheduledPayments(client=client, headers=admin_headers)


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
        plan="Poupa Já - Assistente Financeiro - Mensal - Básico",
    )
