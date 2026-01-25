import logging
from contextlib import asynccontextmanager
from datetime import datetime, timedelta, timezone

from fastapi import FastAPI
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.modules.users.model import User
from app.utils.hashing import hash_password
from app.db.session import SessionLocal

logger = logging.getLogger("uvicorn")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Gerencia o ciclo de vida da aplicação."""

    async with SessionLocal() as session:
        await initialize_admin_user(session)

    yield


async def initialize_admin_user(db: AsyncSession) -> None:
    """Inicializa o usuário admin padrão se não existir."""

    try:
        await _create_admin_user(db)
        logger.info("Admin user created successfully!")

    except IntegrityError:
        logger.info("Admin user already exists. Skipping creation.")
        await db.rollback()

    except Exception as e:
        logger.error("Error creating admin user: %s", e)
        await db.rollback()
        raise


async def _create_admin_user(db: AsyncSession) -> None:
    """Cria o usuário admin no banco de dados."""

    logger.info("Creating default admin user...")

    admin = User(
        username=settings.FIRST_ADMIN_USERNAME,
        phone=settings.FIRST_ADMIN_PHONE,
        email=settings.FIRST_ADMIN_EMAIL,
        password_hash=await hash_password(settings.FIRST_ADMIN_PASSWORD),
        expiration=datetime.now(timezone.utc)
        + timedelta(days=settings.ADMIN_EXPIRATION_DAYS),
        is_admin=True,
        is_premium=True,
        is_active=True,
    )

    db.add(admin)
    await db.commit()
