import os
import sys
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import NullPool

from httpx import AsyncClient, ASGITransport

from app.main import app, create_admin
from app.db.base import Base
from app.core.config import settings
from app.db import get_db
from app.schemas.user import UserRead

import pytest_asyncio
from tests.api_clients import (
    Auth,
    AuthBot,
    BotTransactions,
)

from typing import AsyncGenerator


TEST_DATABASE_URL = str(settings.database_url)


@pytest_asyncio.fixture(scope="session")
async def db_engine():
    """
    Cria o motor do banco de dados para a sessão de testes.
    Usa NullPool para evitar erros de 'InterfaceError' com asyncpg.
    """

    engine = create_async_engine(
        TEST_DATABASE_URL,
        poolclass=NullPool,
        echo=False
    )
    yield engine
    await engine.dispose()


@pytest_asyncio.fixture(scope="function")
async def client(db_engine, request) -> AsyncGenerator[AsyncClient, None]:
    
    async with db_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    TestingSessionLocal = sessionmaker(
        class_=AsyncSession, 
        autocommit=False, 
        autoflush=False, 
        bind=db_engine
    )

    async with TestingSessionLocal() as session:
        await create_admin(session)

    async def override_get_db():
        async with TestingSessionLocal() as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db

    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url='http://test',
    ) as ac:
        yield ac

    app.dependency_overrides.clear()
    async with db_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest_asyncio.fixture(scope='session')
def bot_headers() -> str:
    """Retorna o token do bot para testes."""

    return {
        'x-bot-secret': settings.BOT_API_SECRET
    }


@pytest_asyncio.fixture(scope='function')
async def user(auth_bot: AuthBot) -> UserRead:
    """Cria um usuário padrão para testes."""
    return await auth_bot.register_random_user()


@pytest_asyncio.fixture(scope='function')
async def transactions_bot(
    client: AsyncClient,
    bot_headers: dict,
) -> BotTransactions:
    """Fornece uma instância do TransactionsBot para testes."""

    return BotTransactions(
        client=client,
        default_headers=bot_headers,
    )


@pytest_asyncio.fixture(scope='function')
async def auth_bot(
    client: AsyncClient,
    bot_headers: dict
) -> UserRead:
    
    return AuthBot(
        client=client,
        default_headers=bot_headers,
    )


@pytest_asyncio.fixture(scope='function')
async def auth(
    client: AsyncClient,
) -> Auth:
    return Auth(
        client=client,
    )
