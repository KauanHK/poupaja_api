from fastapi.params import Header
from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.services.user_service import get_user_by_email_or_phone
from app.utils.hashing import verify_password
from app.core.security import create_access_token
from app.models.user import User
from app.core.config import settings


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

    user = await get_user_by_email_or_phone(db, username)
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
        return None

    token = create_access_token(subject=user.id)
    return {"access_token": token, "token_type": "bearer", "user_id": user.id}


def verify_bot_access(x_bot_secret: str = Header(...)):
    """Verifica se a requisição vem do Bot autorizado."""
    
    if x_bot_secret != settings.BOT_API_SECRET:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid Bot Secret"
        )
