import logging
from datetime import datetime, timedelta, timezone

from sqlalchemy import select

from app.core.config import settings
from app.db.session import get_session
from app.models.user import User
from app.utils.hashing import hash_password

logger = logging.getLogger("uvicorn")


async def initialize_admin_user() -> None:
    """Inicializa o usuário admin padrão se não existir."""

    async with await get_session() as db:
        try:
            if await _admin_exists(db):
                logger.info("Admin user already exists. Skipping creation.")
                return

            await _create_admin_user(db)
            logger.info("Admin user created successfully!")

        except Exception as e:
            logger.error("Error creating admin user: %s", e)
            await db.rollback()
            raise


async def _admin_exists(db) -> bool:
    """Verifica se o usuário admin já existe."""
    query = select(User).where(User.email == settings.FIRST_ADMIN_EMAIL)
    result = await db.execute(query)
    return result.scalars().first() is not None


async def _create_admin_user(db) -> None:
    """Cria o usuário admin no banco de dados."""
    logger.info("Creating default admin user...")

    admin = User(
        name="Admin System",
        phone="000000000000",
        email=settings.FIRST_ADMIN_EMAIL,
        password_hash=await hash_password(settings.FIRST_ADMIN_PASSWORD),
        expiration=datetime.now(timezone.utc) + timedelta(days=36500),
        is_admin=True,
        is_premium=True,
    )

    db.add(admin)
    await db.commit()
