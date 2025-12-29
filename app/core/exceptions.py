class PoupaJaException(Exception):
    """Base para todas as exceções da API."""

    def __init__(self, message: str):
        self.message = message
        super().__init__(message)


class InvalidSearchCriteria(PoupaJaException):
    """Lançada quando os parâmetros de busca são inválidos ou conflitantes."""


class UserNotFound(PoupaJaException):
    """Lançada quando um usuário não é encontrado."""


class UserAlreadyExists(PoupaJaException):
    """Lançada quando um usuário já existe."""


class ForbiddenAction(PoupaJaException):
    """Forbidden."""


class InvalidCredentials(PoupaJaException):
    """Lançada quando as credenciais fornecidas são inválidas."""


class NotFound(PoupaJaException):
    """Lançada quando um recurso não é encontrado."""
