"""
Fixtures compartilhadas para todos os testes.
Usa PostgreSQL de testes com transações otimizadas.
"""

import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import asyncio
from datetime import date, timedelta
from typing import AsyncGenerator

from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.pool import NullPool
import pytest
from faker import Faker

from app.main import app
from app.core.startup import initialize_admin_user
from app.db.session import get_db
from app.db.base import Base
from app.core.config import settings
from app.schemas.user import UserCreate
from tests.api_clients import Auth

# URL do banco de testes
TEST_DATABASE_URL = settings.database_url.replace(
    settings.DB_NAME, 
    f'{settings.DB_NAME}_test'
)

# Engine otimizado
test_engine = create_async_engine(
    TEST_DATABASE_URL,
    echo=False,
    poolclass=NullPool,
    future=True,
)

TestSessionLocal = async_sessionmaker(
    test_engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


@pytest.fixture(scope="session")
def event_loop():
    """Event loop para toda a sessão de testes."""
    
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="session", autouse=True)
async def setup_test_database():
    """
    Prepara o banco de testes UMA VEZ.
    - Drop/Create tables
    - Inicializa admin user
    """
    # Drop e recria tabelas
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
    
    # Cria admin inicial (fora da transação de teste)
    async with test_engine.connect() as conn:
        async with conn.begin():
            session = AsyncSession(bind=conn, expire_on_commit=False)
            await initialize_admin_user(session)
            await session.flush()
    
    yield
    
    # Cleanup final
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    
    await test_engine.dispose()


@pytest.fixture
async def db_session() -> AsyncGenerator[AsyncSession, None]:
    """
    Sessão com commit mockado para rollback automático.
    Cada teste é isolado em uma transação.
    """
    connection = await test_engine.connect()
    transaction = await connection.begin()
    
    session = AsyncSession(
        bind=connection,
        expire_on_commit=False,
        join_transaction_mode="create_savepoint"
    )
    
    # Mock do commit - transforma em flush
    async def mock_commit():
        """Commit vira flush - não persiste de verdade."""
        await session.flush()
    
    original_commit = session.commit
    session.commit = mock_commit
    
    yield session
    
    # Restaura commit original
    session.commit = original_commit
    
    # Rollback desfaz tudo
    await session.close()
    await transaction.rollback()
    await connection.close()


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
def auth(client: AsyncClient) -> Auth:
    """Client para endpoints de autenticação."""
    return Auth(
        client=client,
        headers={'x-bot-secret': settings.BOT_API_SECRET},
    )


@pytest.fixture(scope="session")
def fake() -> Faker:
    """
    Instância do Faker para gerar dados.
    Scope session para reutilizar.
    """
    Faker.seed(12345)  # Seed fixo para testes determinísticos
    return Faker('pt_BR')


@pytest.fixture
def user_create(fake: Faker) -> UserCreate:
    """Dados válidos para criar usuário."""
    return UserCreate(
        name=fake.name(),
        phone=fake.cellphone_number()[4:],  # Remove +55
        email=fake.email(),
        password=fake.password(length=10),
        expiration=(date.today() + timedelta(days=365)).isoformat(),
        is_premium=True,
    )


@pytest.fixture
def sample_category_data() -> dict:
    """Dados de exemplo para criar categoria."""
    return {
        "name": "Test Category",
        "type": "expense",
        "color": "#FF5733",
    }


@pytest.fixture
def sample_transaction_data() -> dict:
    """Dados de exemplo para criar transação."""
    return {
        "amount": 100.50,
        "description": "Test transaction",
        "type": "expense",
        "transaction_date": "2024-01-01T10:00:00Z",
        "category_id": 1,
    }


def pytest_configure(config):
    """Configurações globais do pytest."""
    config.addinivalue_line(
        "markers",
        "slow: marca testes lentos"
    )
    config.addinivalue_line(
        "markers",
        "integration: marca testes de integração"
    )
