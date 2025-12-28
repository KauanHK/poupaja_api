from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas.user import UserRead, UserCreate, UserUpdate, UserSearchParams
from app.schemas.auth import LoginIn, Token
from app.services import user_service
from app.services.auth_service import login_user
from app.db.session import get_db
from app.models.user import User
from app.dependencies.auth import (
    get_bot_or_logged_user,
    get_bot_or_current_admin_user,
)

router = APIRouter()


@router.post("/register", response_model=UserRead)
async def register(
    user_in: UserCreate,
    user: User = Depends(get_bot_or_logged_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Registra um usuário.

    Args:
        user_in (UserCreate): Dados do usuário a ser registrado.
        db (AsyncSession, optional): Sessão do banco de dados. Padrão é Depends(get_db).
    """

    return await user_service.create_user(db, user_in, user)


@router.post("/login", response_model=Token)
async def login(
    payload: LoginIn,
    db: AsyncSession = Depends(get_db),
):
    """
    Realiza o login de um usuário.

    Args:
        payload (LoginIn): Dados de login do usuário.
        db (AsyncSession, optional): Sessão do banco de dados. Padrão é Depends(get_db).
    """

    return await login_user(
        db=db,
        username=payload.username,
        password=payload.password
    )
