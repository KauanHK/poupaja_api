from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings


def setup_middleware(app: FastAPI) -> None:
    """Configura todos os middlewares da aplicação."""

    setup_cors(app)
    # Adicione outros middlewares aqui conforme necessário


def setup_cors(app: FastAPI) -> None:
    """Configura o middleware CORS."""

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
