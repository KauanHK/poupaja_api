import logging

from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from app.core.exceptions import (
    InvalidCredentials,
    InvalidSearchCriteria,
    NotFound,
    PermissionDenied,
    AlreadyExists,
    NotFound,
    UniqueConstraintViolation,
    CaktoError,
    ValidationError,
    ForbiddenAction,
)

logger = logging.getLogger(__name__)


def create_error_response(status_code: int, message: str) -> JSONResponse:
    """Cria uma resposta de erro padronizada."""
    return JSONResponse(
        status_code=status_code,
        content={"message": message},
    )


def register_exception_handlers(app: FastAPI) -> None:
    """Registra todos os manipuladores de exceção personalizados."""

    exception_mappings: list[tuple[type[Exception], int]] = [
        (NotFound, status.HTTP_404_NOT_FOUND),
        (NotFound, status.HTTP_404_NOT_FOUND),
        (AlreadyExists, status.HTTP_409_CONFLICT),
        (InvalidSearchCriteria, status.HTTP_400_BAD_REQUEST),
        (InvalidCredentials, status.HTTP_401_UNAUTHORIZED),
        (PermissionDenied, status.HTTP_403_FORBIDDEN),
        (ForbiddenAction, status.HTTP_403_FORBIDDEN),
        (UniqueConstraintViolation, status.HTTP_409_CONFLICT),
        (CaktoError, status.HTTP_400_BAD_REQUEST),
        (ValidationError, status.HTTP_422_UNPROCESSABLE_CONTENT),
    ]

    logger.debug("Registrando %s exceptions handlers ", len(exception_mappings))
    for exception_class, status_code in exception_mappings:
        register_handler(app, exception_class, status_code)


def register_handler(
    app: FastAPI,
    exception_class: type[Exception],
    status_code: int,
) -> None:
    """Registra um handler genérico para uma exceção específica."""

    async def handler(request: Request, exc: Exception) -> JSONResponse:
        return create_error_response(status_code, str(exc))

    app.exception_handler(exception_class)(handler)
