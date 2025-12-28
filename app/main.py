from fastapi import FastAPI, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.routers import router
from app.models.user import User
from app.utils.hashing import hash_password
from app.core.config import settings
from app.db.session import get_db
from app.core.exceptions import (
    UserAlreadyExists,
    UserNotFound,
    InvalidSearchCriteria,
    InvalidCredentials,
    NotFound,
)

from contextlib import asynccontextmanager
from datetime import datetime, timezone, timedelta
import logging


logger = logging.getLogger("uvicorn")


async def create_admin(db: AsyncSession):
    """Cria um superusuário se não existir nenhum."""

    try:
        query = select(User).where(User.email == settings.FIRST_ADMIN_EMAIL)
        result = await db.execute(query)
        admin_user = result.scalars().first()

        if admin_user:
            logger.info("Admin user already exists. Skipping creation.")
            return

        logger.info("Creating default admin user...")
        new_admin = User(
            name='Admin System',
            phone='000000000000',
            email=settings.FIRST_ADMIN_EMAIL,
            password_hash=await hash_password(settings.FIRST_ADMIN_PASSWORD),
            expiration=datetime.now(timezone.utc) + timedelta(days=36500),
            is_admin=True,
            is_premium=True,
        )

        db.add(new_admin)
        await db.commit()
        logger.info("Admin user created successfully!")

    except Exception as e:
        logger.error(f"Error creating admin user: {e}")
        await db.rollback()


def mount_exceptions_handler(app: FastAPI):
    """Adiciona manipuladores de exceção personalizados ao aplicativo FastAPI."""


    @app.exception_handler(UserNotFound)
    async def user_not_found_handler(request, exc: UserNotFound):
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={
                'message': exc.message,
            },
        )
    

    @app.exception_handler(UserAlreadyExists)
    async def user_already_exists_handler(request, exc: UserAlreadyExists):
        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT,
            content={
                'message': exc.message
            },
        )
    

    @app.exception_handler(InvalidSearchCriteria)
    async def invalid_search_criteria_handler(request, exc: InvalidSearchCriteria):
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={
                'message': exc.message
            },
        )
    

    @app.exception_handler(InvalidCredentials)
    async def invalid_credentials_handler(request, exc: InvalidCredentials):
        return JSONResponse(
            status_code=status.HTTP_401_UNAUTHORIZED,
            content={
                'message': exc.message
            },
        )
    

    @app.exception_handler(NotFound)
    async def not_found_handler(request, exc: NotFound):
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={
                'message': exc.message
            },
        )


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with asynccontextmanager(get_db)() as db:
        await create_admin(db)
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

    app.include_router(router)
    mount_exceptions_handler(app)

    return app


app = create_app()
