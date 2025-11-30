from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas.user import UserCreate, UserRead
from app.schemas.auth import LoginIn, Token
from app.services.user_service import create_user, get_user_by_email_or_phone, get_current_user_id
from app.services.auth_service import login_user
from app.db.session import get_db
from app.models.user import User

router = APIRouter()


@router.post("/register", response_model=UserRead)
async def register(
    user_in: UserCreate,
    db: AsyncSession = Depends(get_db),
    user_id: int = Depends(get_current_user_id)
):
    """
    Registra um usuário.

    Args:
        user_in (UserCreate): Dados do usuário a ser registrado.
        db (AsyncSession, optional): Sessão do banco de dados. Padrão é Depends(get_db).
    """

    existing = await get_user_by_email_or_phone(db, user_in.email or user_in.phone)
    if existing:
        raise HTTPException(status_code=400, detail="Usuário já cadastrado")
    try:
        user = await create_user(db, user_in, user_id)
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    return user


@router.post("/login", response_model=Token)
async def login(payload: LoginIn, db: AsyncSession = Depends(get_db)):
    """
    Realiza o login de um usuário.

    Args:
        payload (LoginIn): Dados de login do usuário.
        db (AsyncSession, optional): Sessão do banco de dados. Padrão é Depends(get_db).
    """

    result = await login_user(db, payload.username, payload.password)
    if not result:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    return result
