"""Exceções customizadas da aplicação."""


class AppException(Exception):
    """Exceção base da aplicação."""

    def __init__(self, message: str):
        self.message = message
        super().__init__(self.message)


class NotFound(AppException):
    """Recurso não encontrado (404)."""


class MultipleResultsFound(AppException):
    """Múltiplos registros encontrados quando apenas um era esperado (500)."""


class ForbiddenAction(AppException):
    """Acesso proibido (403)."""


class AlreadyExists(AppException):
    """Categoria já existe (409)."""


class InvalidCredentials(AppException):
    """Credenciais inválidas (401)."""


class PermissionDenied(AppException):
    """Permissão negada (403)."""


class TokenExpired(AppException):
    """Token expirado (401)."""


class ValidationError(AppException):
    """Erro de validação de dados (422)."""


class InvalidSearchCriteria(ValidationError):
    """Critérios de busca inválidos."""


class BusinessRuleError(AppException):
    """Violação de regra de negócio (400)."""


class InsufficientBalance(BusinessRuleError):
    """Saldo insuficiente."""


class LimitExceeded(BusinessRuleError):
    """Limite excedido."""


class UniqueConstraintViolation(BusinessRuleError):
    """Violação de restrição de unicidade."""


class CaktoError(AppException):
    """Erro genérico relacionado ao Cakto."""


class IntegrityError(AppException):
    """Erro de integridade do banco de dados."""
