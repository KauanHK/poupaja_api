import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest
from httpx import AsyncClient, ASGITransport # Adicionado ASGITransport

from app.db.base import Base
from app.db.session import get_engine, get_session_factory, get_db
from app.core.config import settings
from app import create_app


@pytest.fixture(scope="session")
def anyio_backend():
    return "asyncio"


@pytest.fixture(scope="session", autouse=True)
async def prepare_db():
    """
    Cria as tabelas no início da sessão de testes e as remove ao final.
    """
    # Importa os modelos para garantir que o metadata do SQLAlchemy os reconheça
    import app.models.user  # noqa: F401
    import app.models.transactions  # noqa: F401
    import app.models.scheduled_payments  # noqa: F401
    import app.models.categories  # noqa: F401

    engine = get_engine()
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    yield
    
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest.fixture
async def client():
    """
    Cria uma instância do app para cada teste e sobrescreve a dependência do BD.
    """

    app = create_app()

    # Sobrescreve a dependência get_db para usar uma sessão de teste
    SessionFactory = get_session_factory()

    async def _get_test_db():
        async with SessionFactory() as session:
            yield session

    app.dependency_overrides[get_db] = _get_test_db

    transport = ASGITransport(app=app)
    
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac
