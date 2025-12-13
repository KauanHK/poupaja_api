from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select

from app.db import SessionLocal
from app.routers import auth, users, transactions, scheduled_payments, categories
from app.models.user import User
from app.utils.hashing import hash_password
from app.core.config import settings

from contextlib import asynccontextmanager
from datetime import datetime, timezone, timedelta
import logging
import os


logger = logging.getLogger("uvicorn")


async def create_admin(app: FastAPI):
    """Cria um superusuário se não existir nenhum."""

    async with SessionLocal() as db:
        try:
            query = select(User).where(User.email == 'suportepoupaja@gmail.com')
            result = await db.execute(query)
            admin_user = result.scalars().first()

            if admin_user:
                logger.info("Admin user already exists. Skipping creation.")
                return

            logger.info("Creating default admin user...")
            new_admin = User(
                name='Admin System',
                phone='000000000000',
                email='suportepoupaja@gmail.com',
                password_hash=hash_password(settings.FIRST_ADMIN_PASSWORD),
                expiration=datetime.now(timezone.utc) + timedelta(days=36500),
                is_admin=True,
            )

            db.add(new_admin)
            await db.commit()
            logger.info("Admin user created successfully!")

        except Exception as e:
            logger.error(f"Error creating admin user: {e}")
            await db.rollback()


@asynccontextmanager
async def lifespan(app: FastAPI):
    await create_admin(app)
    yield

def create_app() -> FastAPI:

    app = FastAPI(lifespan=lifespan)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=['*'],
        allow_credentials=True,
        allow_methods=['*'],
        allow_headers=['*'],
    )

    app.include_router(auth.router, prefix='/auth', tags=['auth'])
    app.include_router(users.router, prefix='/users', tags=['users'])
    app.include_router(transactions.router, prefix='/transactions', tags=['transactions'])
    app.include_router(scheduled_payments.router, prefix='/scheduled-payments', tags=['scheduled_payments'])
    app.include_router(categories.router, prefix='/categories', tags=['categories'])

    return app

app = create_app()
