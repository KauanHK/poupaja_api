from fastapi.params import Header
from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.services.user_service import get_user_by_query
from app.utils.hashing import verify_password
from app.core.security import create_access_token
from app.models.user import User
from app.core.config import settings
from app.core.exceptions import InvalidCredentials


async def authenticate_user(
    db: AsyncSession,
    username: str,
    password: str
) -> User | None:
    """
    Autentica um usuário.

    Args:
        db (AsyncSession): Sessão do banco de dados.
        username (str): Nome de usuário (email ou telefone).
        password (str): Senha do usuário.
    """

    user = await get_user_by_query(
        db=db,
        email=username,
    )
    if not user:
        return None
    if not user.is_premium:
        raise HTTPException(
            status_code=403,
            detail="Acesso negado. Usuário não é premium."
        )
    if not user.is_active:
        return None
    if not await verify_password(password, user.password_hash):
        return None
    return user


async def login_user(
    db: AsyncSession, 
    username: str, 
    password: str
) -> dict | None:
    """
    Realiza o login de um usuário.

    Args:
        db (AsyncSession): Sessão do banco de dados.
        username (str): Nome de usuário (email ou telefone).
        password (str): Senha do usuário.
    """

    user = await authenticate_user(db, username, password)
    if not user:
        raise InvalidCredentials('Invalid username or password')

    token = create_access_token(subject=user.id)
    return {"access_token": token, "token_type": "bearer", "user_id": user.id}
    