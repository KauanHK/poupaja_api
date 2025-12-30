"""
Fixtures compartilhadas para todos os testes.
Coloque este arquivo em: tests/conftest.py
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest
import asyncio
from typing import AsyncGenerator, Generator
from unittest.mock import AsyncMock

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient

from app.main import app
from app.db.base import Base


@pytest.fixture(scope="session")
def event_loop() -> Generator:
    """Cria um event loop para toda a sessão de testes."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="session")
async def test_engine():
    """Engine de teste (banco em memória ou de teste)."""

    engine = create_async_engine(
        "sqlite+aiosqlite:///:memory:",
        echo=False,
    )
    
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    yield engine
    
    await engine.dispose()


@pytest.fixture
async def db_session(test_engine) -> AsyncGenerator[AsyncSession, None]:
    """Sessão de banco de dados para testes."""

    async_session = sessionmaker(
        test_engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )
    
    async with async_session() as session:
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
def mock_db_session():
    """Mock da sessão do banco de dados."""
    return AsyncMock(spec=AsyncSession)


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
