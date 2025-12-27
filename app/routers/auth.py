from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas.user import UserCreate, UserRead
from app.schemas.auth import LoginIn, Token
from app.services.user_service import create_user, get_user_by_query
from app.services.auth_service import login_user
from app.db.session import get_db
from app.models.user import User
from app.dependencies.user import get_current_user

router = APIRouter()


@router.post("/register", response_model=UserRead)
async def register(
    user_in: UserCreate,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Registra um usuário.

    Args:
        user_in (UserCreate): Dados do usuário a ser registrado.
        db (AsyncSession, optional): Sessão do banco de dados. Padrão é Depends(get_db).
    """

    return await create_user(db, user_in, user)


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
