from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

from typing import AsyncGenerator

from app.core.config import settings

import logging

logging.basicConfig()
logger = logging.getLogger("poupaja.db")

engine = create_async_engine(settings.database_url, echo = False, future = True)

SessionLocal = sessionmaker(
    autocommit = False,
    autoflush = False,
    bind = engine,
    class_ = AsyncSession,
    expire_on_commit = False
)


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with SessionLocal() as session:
        yield session
