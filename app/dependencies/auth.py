from fastapi import Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.models.user import User
from app.schemas.auth import LoginIn
from app.services.auth_service import login_user

from .bot import get_bot_user
from .user import get_current_user


async def get_bot_or_logged_user(
    bot_user: User | None = Depends(get_bot_user),
    user: User | None = Depends(get_current_user),
) -> User:
    """
    Obtém o usuário atual, seja ele um bot autorizado ou um usuário autenticado.

    Args:
        x_bot_secret (str, optional): Cabeçalho de segredo do bot. Padrão é None.
        db (AsyncSession, optional): Sessão do banco de dados. Padrão é Depends(get_db).
    """

    if bot_user is None and user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Unauthorized",
        )

    return bot_user or user


async def get_bot_or_current_admin_user(
    bot_or_user: User = Depends(get_bot_or_logged_user),
) -> User:
    """
    Obtém o usuário atual, seja ele um bot autorizado ou um usuário autenticado,
    e verifica se ele é um administrador.

    Args:
        bot_or_user (User, optional):
            Usuário obtido a partir de get_bot_or_logged_user.
    """

    print("test")

    if not bot_or_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Forbidden: Admins only",
        )

    return bot_or_user
