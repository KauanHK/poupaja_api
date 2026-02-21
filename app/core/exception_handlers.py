import logging

from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from sqlalchemy.exc import DataError as SQLAlchemyDataError
from sqlalchemy.exc import IntegrityError as SQLAlchemyIntegrityError
from sqlalchemy.exc import StatementError as SQLAlchemyStatementError

from app.core.exceptions import (
    AlreadyExists,
    CaktoError,
    ForbiddenAction,
    InvalidCredentials,
    InvalidSearchCriteria,
    NotFound,
    PermissionDenied,
    UniqueConstraintViolation,
    ValidationError,
)

logger = logging.getLogger(__name__)


def create_error_response(status_code: int, message: str) -> JSONResponse:
    """Cria uma resposta de erro padronizada."""
    return JSONResponse(
        status_code=status_code,
        content={"message": message},
    )


def _database_error_message(exc: Exception, fallback: str) -> str:
    """Extrai mensagem legível de erros de banco sem expor traceback interno."""

    detail = getattr(getattr(exc, "orig", None), "diag", None)
    if detail is not None:
        constraint_name = getattr(detail, "constraint_name", None)
        if constraint_name:
            return f"Operação inválida: violação de restrição ({constraint_name})."

    raw_message = str(getattr(exc, "orig", "")).strip()
    if raw_message:
        return raw_message

    return fallback


def register_exception_handlers(app: FastAPI) -> None:
    """Registra todos os manipuladores de exceção personalizados."""

    exception_mappings: list[tuple[type[Exception], int]] = [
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

    @app.exception_handler(SQLAlchemyIntegrityError)
    async def sqlalchemy_integrity_error_handler(
        request: Request,
        exc: SQLAlchemyIntegrityError,
    ) -> JSONResponse:
        message = _database_error_message(
            exc,
            fallback="Operação não pôde ser concluída por conflito de dados.",
        )
        return create_error_response(status.HTTP_409_CONFLICT, message)

    @app.exception_handler(SQLAlchemyDataError)
    @app.exception_handler(SQLAlchemyStatementError)
    async def sqlalchemy_validation_error_handler(
        request: Request,
        exc: Exception,
    ) -> JSONResponse:
        message = _database_error_message(
            exc,
            fallback="Dados inválidos para a operação solicitada.",
        )
        return create_error_response(status.HTTP_422_UNPROCESSABLE_CONTENT, message)


def register_handler(
    app: FastAPI,
    exception_class: type[Exception],
    status_code: int,
) -> None:
    """Registra um handler genérico para uma exceção específica."""

    async def handler(request: Request, exc: Exception) -> JSONResponse:
        return create_error_response(status_code, str(exc))

    app.exception_handler(exception_class)(handler)
