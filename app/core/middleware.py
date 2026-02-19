import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings

logger = logging.getLogger(__name__)


def setup_middleware(app: FastAPI) -> None:
    """Configura todos os middlewares da aplicação."""

    logger.debug("Configurando middlewares...")
    setup_cors(app)


def setup_cors(app: FastAPI) -> None:
    """Configura o middleware CORS."""

    logger.debug("Configurando CORS...")
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
