from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, or_
from fastapi import Depends, HTTPException, status
from jose.exceptions import JWTError
from dataclasses import dataclass

from app.models.user import User
from app.db.session import get_db
from app.core.security import decode_access_token
from app.core.exceptions import UserNotFound
from app.services import user_service

auth_scheme = HTTPBearer(auto_error=False)


async def get_current_user_id(
    token: HTTPAuthorizationCredentials | None = Depends(auth_scheme)
) -> int | None:
    """
    Obtém o ID do usuário atual a partir do token de autorização, se disponível.

    Args:
        token (HTTPAuthorizationCredentials, optional): Credenciais de autorização HTTP. Padrão é Depends(auth_scheme).
    """

    if not token or not token.credentials:
        return None
    
    if token.scheme.lower() != "bearer" or not token.credentials:
        return None
    try:
        payload = decode_access_token(token.credentials)
    except JWTError:
        return None
    return int(payload.get("sub"))


def get_current_user_id_required(
    user_id: int | None = Depends(get_current_user_id),
) -> int:
    """
    Obtém o ID do usuário atual a partir do token de autorização.
    Levanta uma exceção se o ID do usuário não estiver disponível.

    Args:
        user_id (int, optional): ID do usuário atual. Padrão é Depends(get_current_user_id).
    """

    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail='Token inválido ou expirado.',
        )
    return user_id


async def get_current_user(
    user_id: int = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
) -> User:
    """
    Obtém o usuário atual a partir do ID do usuário.

    Args:
        user_id (int, optional): ID do usuário atual. Padrão é Depends(get_current_user_id).
        db (AsyncSession, optional): Sessão do banco de dados. Padrão é Depends(get_db).
    """

    if user_id is None:
        return None

    try:
        return await user_service.get_user(
            db=db,
            user_id=user_id,
        )
    except UserNotFound:
        return None


async def get_logged_user(
    user: User = Depends(get_current_user),
) -> User:
    """
    Obtém o usuário logado a partir do ID do usuário.

    Args:
        user_id (int, optional): ID do usuário logado. Padrão é Depends(get_current_user_id).
        db (AsyncSession, optional): Sessão do banco de dados. Padrão é Depends(get_db).
    """

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail='Token inválido ou expirado.',
        )
    return user


async def get_valid_user(
    user_id: int,
    db: AsyncSession = Depends(get_db),
) -> User:
    """
    Obtém um usuário pelo seu ID.

    Args:
        user_id (int): ID do usuário a ser obtido.
        db (AsyncSession, optional): Sessão do banco de dados. Padrão é Depends(get_db).
    """

    return await user_service.get_user(
        db=db,
        user_id=user_id,
    )
