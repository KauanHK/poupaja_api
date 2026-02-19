import logging

from fastapi import FastAPI

from app.core.config import settings
from app.core.middleware import setup_middleware
from app.core.startup import lifespan
from app.core.exception_handlers import register_exception_handlers
from app.core.logging import setup_logging
from app.api import router

logger = logging.getLogger(__name__)


def create_app() -> FastAPI:
    """Factory para criar e configurar a aplicação FastAPI."""

    logger.info("Criando a aplicação FastAPI...")
    app = FastAPI(
        title=settings.PROJECT_NAME,
        version=settings.VERSION,
        lifespan=lifespan,
    )

    setup_logging()
    setup_middleware(app)
    app.include_router(router)
    register_exception_handlers(app)

    return app


app = create_app()
