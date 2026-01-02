import logging
from datetime import datetime, timedelta, timezone

from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.models.user import User
from app.utils.hashing import hash_password

logger = logging.getLogger("uvicorn")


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
