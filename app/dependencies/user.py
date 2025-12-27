from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, or_
from fastapi import Depends, HTTPException, status
from jose.exceptions import JWTError
from dataclasses import dataclass

from app.models.user import User
from app.db.session import get_db
from app.core.security import decode_access_token
from app.services import user_service

auth_scheme = HTTPBearer()


def get_current_user_id(
    token: HTTPAuthorizationCredentials = Depends(auth_scheme)
) -> int:
    """
    Obtém o ID do usuário atual a partir do token de autorização.

    Args:
        token (HTTPAuthorizationCredentials, optional): Credenciais de autorização HTTP. Padrão é Depends(auth_scheme).
    """

    if not token.credentials:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing authorization header")
    
    if token.scheme.lower() != "bearer" or not token.credentials:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid authorization header")
    try:
        payload = decode_access_token(token.credentials)
    except JWTError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
    return int(payload.get("sub"))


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

    return await user_service.get_user(
        db=db,
        user_id=user_id,
    )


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
