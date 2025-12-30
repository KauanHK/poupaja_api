from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.core.config import settings
from app.core.middleware import setup_middleware
from app.core.startup import initialize_admin_user
from app.routers import router
from app.core.exception_handlers import register_exception_handlers
from app.db.session import SessionLocal


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Gerencia o ciclo de vida da aplicação."""

    async with SessionLocal() as session:
        await initialize_admin_user(session)

    yield


def create_app() -> FastAPI:
    """Factory para criar e configurar a aplicação FastAPI."""

    app = FastAPI(
        title=settings.PROJECT_NAME,
        version=settings.VERSION,
        lifespan=lifespan,
    )

    # Configura middleware
    setup_middleware(app)

    # Registra rotas
    app.include_router(router)

    # Registra exception handlers
    register_exception_handlers(app)

    return app


app = create_app()
