import logging
from typing import AsyncGenerator

from sqlalchemy.ext.asyncio import (
    AsyncSession,
    create_async_engine,
    async_sessionmaker,
)

from app.core.config import settings

logging.basicConfig()
logger = logging.getLogger("poupaja.db")

engine = create_async_engine(
    settings.database_url,
    echo=False,
    future=True,
    pool_pre_ping=True,  # Verifica conexões antes de usar
    pool_size=5,  # Tamanho do pool de conexões
    max_overflow=10,  # Conexões extras permitidas
)

SessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    autocommit=False,
    autoflush=False,
    expire_on_commit=False,
)


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    Dependency para obter sessão do banco de dados.
    Usado em rotas FastAPI com Depends(get_db).
    """
    async with SessionLocal() as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


async def get_session() -> AsyncSession:
    """
    Cria uma nova sessão para uso direto (fora de rotas).
    Útil para scripts, startup, etc.
    Lembre-se de fechar a sessão manualmente ou usar como context manager.
    """
    return SessionLocal()
