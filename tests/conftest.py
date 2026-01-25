"""
Fixtures globais para testes.
Banco PostgreSQL assíncrono com isolamento por transação.
"""

import asyncio
from typing import AsyncGenerator

import pytest
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    create_async_engine,
)
from sqlalchemy.pool import NullPool

from app.core.config import settings
from app.core.startup import initialize_admin_user
from app.db.base import Base

TEST_DATABASE_URL = settings.database_url.replace(
    settings.DB_NAME, f"{settings.DB_NAME}_test"
)


@pytest.fixture(scope="session")
def event_loop():
    """Event loop compartilhado por toda a sessão de testes."""
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="session")
async def async_engine():
    engine = create_async_engine(
        TEST_DATABASE_URL,
        echo=False,
        poolclass=NullPool,
        future=True,
    )
    yield engine
    await engine.dispose()


@pytest.fixture(scope="session", autouse=True)
async def prepare_database(async_engine):
    async with async_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)

    # Dados globais (admin)
    async with async_engine.connect() as conn:
        async with conn.begin():
            session = AsyncSession(bind=conn, expire_on_commit=False)
            await initialize_admin_user(session)
            await session.flush()

    yield

    async with async_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest.fixture
async def db_connection(async_engine):
    connection = await async_engine.connect()
    transaction = await connection.begin()
    yield connection
    await transaction.rollback()
    await connection.close()


@pytest.fixture
async def db_session(db_connection) -> AsyncGenerator[AsyncSession, None]:
    session = AsyncSession(
        bind=db_connection,
        expire_on_commit=False,
        join_transaction_mode="create_savepoint",
    )

    async def fake_commit():
        await session.flush()

    session.commit = fake_commit  # type: ignore

    yield session

    await session.close()


def pytest_configure(config):
    config.addinivalue_line("markers", "slow: testes lentos")
    config.addinivalue_line("markers", "integration: testes de integração")
    config.addinivalue_line("markers", "repository: testes de repositório")
    config.addinivalue_line("markers", "service: testes de service")
