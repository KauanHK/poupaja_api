class PoupaJaException(Exception):
    """Base para todas as exceções da API."""
    
    def __init__(self, message: str):
        self.message = message
        super().__init__(message)


class InvalidSearchCriteria(PoupaJaException):
    """Lançada quando os parâmetros de busca são inválidos ou conflitantes."""
    pass


class UserNotFound(PoupaJaException):
    """Lançada quando um usuário não é encontrado."""
    pass


class UserAlreadyExists(PoupaJaException):
    """Lançada quando um usuário já existe."""
    pass


class ForbiddenAction(PoupaJaException):
    """Forbidden."""
    pass


class InvalidCredentials(PoupaJaException):
    """Lançada quando as credenciais fornecidas são inválidas."""
    pass


class NotFound(PoupaJaException):
    """Lançada quando um recurso não é encontrado."""
    pass
