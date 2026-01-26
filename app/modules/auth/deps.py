"""Dependências de autenticação e autorização."""

from typing import Annotated

from fastapi import Depends, HTTPException, status, Header
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose.exceptions import JWTError

from app.modules.users.model import User
from app.modules.auth.repository import AuthRepository
from app.modules.auth.service import AuthService
from app.modules.users.service import UserService
from app.modules.plans.deps import PlanServiceDep
from app.core.security import decode_access_token
from app.core.exceptions import NotFound

from app.db.deps import DBSession
from app.modules.users.deps import UserServiceDep, UserRepositoryDep
from app.core.config import settings
from app.common.deps import UnitOfWorkDep

auth_scheme = HTTPBearer(auto_error=False)


def get_auth_repository(db: DBSession) -> AuthRepository:
    """Factory para criar AuthRepository."""
    return AuthRepository(session=db)


def get_auth_service(
    user_repository: UserRepositoryDep,
    plan_service: PlanServiceDep,
    uow: UnitOfWorkDep,
    auth_repository: AuthRepository = Depends(get_auth_repository),
) -> AuthService:
    """Factory para criar AuthService."""
    return AuthService(
        uow=uow,
        auth_repository=auth_repository,
        user_repository=user_repository,
        plan_service=plan_service,
    )


async def get_logged_user_id(
    token: HTTPAuthorizationCredentials | None = Depends(auth_scheme),
) -> int | None:
    """
    Obtém o ID do usuário atual a partir do token de autorização, se disponível.

    Args:
        token (HTTPAuthorizationCredentials, optional):
            Credenciais de autorização HTTP. Padrão é Depends(auth_scheme).
    """

    if not token or not token.credentials:
        return None

    if token.scheme.lower() != "bearer" or not token.credentials:
        return None
    try:
        payload = decode_access_token(token.credentials)
    except JWTError:
        return None
    return int(payload["sub"])


def get_logged_user_id_required(
    user_id: int | None = Depends(get_logged_user_id),
) -> int:
    """
    Obtém o ID do usuário atual a partir do token de autorização.
    Levanta uma exceção se o ID do usuário não estiver disponível.

    Args:
        user_id (int, optional):
            ID do usuário atual. Padrão é Depends(get_current_user_id).
    """

    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido ou expirado.",
        )
    return user_id


async def get_logged_user(
    service: UserServiceDep,
    user_id: int | None = Depends(get_logged_user_id),
) -> User | None:
    """
    Obtém o usuário logado a partir do ID do usuário.

    Args:
        user_id (int, optional):
            ID do usuário logado. Padrão é Depends(get_logged_user_id).
        service (UserService, optional):
            Serviço de usuário. Padrão é Depends(get_user_service).
    """

    if user_id is None:
        return None

    try:
        user = await service.get_by_id(user_id=user_id)
    except NotFound:
        return None

    return user


async def get_logged_user_required(
    user: User | None = Depends(get_logged_user),
) -> User:
    """
    Obtém o usuário logado a partir do ID do usuário.

    Args:
        user_id (int, optional):
            ID do usuário logado. Padrão é Depends(get_logged_user_id).
        service (UserService, optional):
            Serviço de usuário. Padrão é Depends(get_user_service).
    """

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido ou expirado.",
        )

    return user


async def get_bot_user(
    service: UserServiceDep,
    x_bot_secret: str = Header(None),
) -> User | None:
    """Obtém o usuário bot autorizado, se o segredo estiver correto."""

    if x_bot_secret is None or x_bot_secret != settings.BOT_API_SECRET:
        return None
    return await service.get_by_id(user_id=1)


async def get_bot_user_required(
    bot_user: User | None = Depends(get_bot_user),
) -> User:
    """Verifica se a requisição vem do Bot autorizado."""

    if bot_user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Unauthorized bot",
        )
    return bot_user


async def get_bot_or_logged_user(
    bot_user: User | None = Depends(get_bot_user),
    user: User | None = Depends(get_logged_user),
) -> User:
    """
    Obtém o usuário atual, seja ele um bot autorizado ou um usuário autenticado.
    Levanta HTTPException 401 se nenhum dos dois estiver disponível.

    Args:
        bot_user (User, optional):
            Usuário bot obtido a partir de get_bot_user.
        user (User, optional):
            Usuário autenticado obtido a partir de get_logged_user.
    """

    if bot_user is not None:
        return bot_user

    if user is not None:
        return user

    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Unauthorized",
    )


async def get_bot_or_logged_admin_user(
    bot_or_user: User = Depends(get_bot_or_logged_user),
) -> User:
    """
    Obtém o usuário atual, seja ele um bot autorizado ou um usuário autenticado,
    e verifica se ele é um administrador.

    Args:
        bot_or_user (User, optional):
            Usuário obtido a partir de get_bot_or_logged_user.
    """

    if not bot_or_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Forbidden: Admins only",
        )

    return bot_or_user


def get_bot_or_admin_service(
    service: AuthService = Depends(get_auth_service),
    current_user: User = Depends(get_bot_or_logged_admin_user),
) -> AuthService:
    """Factory para criar AuthService com verificação de admin."""
    return service


def get_bot_or_admin_user_service(
    service: UserServiceDep,
    user: User = Depends(get_bot_or_logged_admin_user),
) -> UserService:
    """Factory para criar UserService com verificação de admin."""
    return service


async def get_bot_user(
    db: DBSession,
    x_bot_secret: str = Header(None),
) -> User | None:

    if x_bot_secret is None or x_bot_secret != settings.BOT_API_SECRET:
        return None
    return await db.get(User, 1)


async def get_bot_user_required(
    bot_user: User = Depends(get_bot_user),
) -> User:
    """Verifica se a requisição vem do Bot autorizado."""

    if bot_user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Unauthorized bot",
        )
    return bot_user


LoginRequired = Depends(get_bot_or_logged_user)
RequireAdminUser = Depends(get_bot_or_logged_admin_user)

AuthServiceDep = Annotated[AuthService, Depends(get_auth_service)]
AuthServiceBotOrAdminDep = Annotated[AuthService, Depends(get_bot_or_admin_service)]
UserServiceBotOrAdminDep = Annotated[
    UserService, Depends(get_bot_or_admin_user_service)
]

BotOrUserDep = Annotated[User, Depends(get_bot_or_logged_user)]
BotOrAdminUserDep = Annotated[User, RequireAdminUser]

LoggedUserIDDep = Annotated[int | None, Depends(get_logged_user_id)]
LoggedUserIDRequiredDep = Annotated[int, Depends(get_logged_user_id_required)]

LoggedUserDep = Annotated[User | None, Depends(get_logged_user)]
LoggedUserRequiredDep = Annotated[User, Depends(get_logged_user_required)]

BotUserDep = Annotated[User, Depends(get_bot_user)]
BotUserRequiredDep = Annotated[User, Depends(get_bot_user_required)]
