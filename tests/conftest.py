"""
Fixtures compartilhadas para todos os testes.
Usa PostgreSQL de testes (mais confiável que SQLite).
"""

import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import asyncio
from datetime import date, timedelta
from typing import AsyncGenerator, Generator

from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.ext.asyncio import async_sessionmaker
from sqlalchemy.pool import NullPool
import pytest
from faker import Faker

from app.main import app
from app.core.startup import initialize_admin_user
from app.db.session import get_db
from app.db.base import Base
from app.core.config import settings
from app.schemas.user import UserCreate
from app.core.config import settings
from tests.api_clients import Auth

TEST_DATABASE_URL = settings.database_url.replace(settings.DB_NAME, f'{settings.DB_NAME}_test')

test_engine = create_async_engine(
    TEST_DATABASE_URL,
    echo=False,
    poolclass=NullPool,
)

TestSessionLocal = async_sessionmaker(
    test_engine,
    class_=AsyncSession,
    autocommit=False,
    autoflush=False,
    expire_on_commit=False,
)


@pytest.fixture(scope="session")
def event_loop() -> Generator:
    """Cria um event loop para toda a sessão de testes."""
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="function", autouse=True)
async def setup_test_database():
    """
    Configura o banco de testes.
    - Cria todas as tabelas
    - Inicializa admin user
    - Limpa após os testes
    """

    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
    
    async with TestSessionLocal() as session:
        await initialize_admin_user(session)
    
    async def get_test_db() -> AsyncGenerator[AsyncSession, None]:
        async with TestSessionLocal() as session:
            try:
                yield session
            finally:
                await session.rollback()
    
    app.dependency_overrides[get_db] = get_test_db
    
    yield
    
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    
    await test_engine.dispose()


@pytest.fixture
async def db_session() -> AsyncGenerator[AsyncSession, None]:
    """
    Sessão de banco de dados para testes.
    Faz rollback automático após cada teste.
    """
    async with TestSessionLocal() as session:
        yield session
        await session.rollback()


@pytest.fixture
def client() -> TestClient:
    """Cliente de teste do FastAPI."""
    return TestClient(app)


@pytest.fixture
def auth_headers() -> dict:
    """Headers de autenticação para testes."""
    return {
        "Authorization": "Bearer fake-token-for-testing"
    }


@pytest.fixture
def sample_category_data():
    """Dados de exemplo para criar categoria."""
    return {
        "name": "Test Category",
        "type": "expense",
        "color": "#FF5733",
    }


@pytest.fixture
def sample_transaction_data():
    """Dados de exemplo para criar transação."""
    return {
        "amount": 100.50,
        "description": "Test transaction",
        "type": "expense",
        "transaction_date": "2024-01-01T10:00:00Z",
        "category_id": 1,
    }


@pytest.fixture
def fake():
    return Faker('pt_BR')


@pytest.fixture
def user_create(fake: Faker) -> UserCreate:
    return UserCreate(
        name=fake.name(),
        phone=fake.phone_number(),
        email=fake.email(),
        password=fake.password(length=10),
        expiration=(date.today() + timedelta(days=365)).isoformat(),
        is_premium=True,
    )


@pytest.fixture
def auth(client) -> Auth:
    return Auth(
        client=client,
        headers={
            'x-bot-secret': settings.BOT_API_SECRET,
        },
    )
