from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas.user import UserCreate, UserRead
from app.services.user_service import create_user, get_user_by_email_or_phone
from app.db.session import get_db
from app.services.auth_service import verify_bot_access

router = APIRouter()


@router.post("/register", response_model=UserRead, status_code=status.HTTP_201_CREATED)
async def register(
    user_in: UserCreate,
    db: AsyncSession = Depends(get_db),
    _: None = Depends(verify_bot_access)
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
        user = await create_user(
            db=db,
            user_in=user_in,
            current_user_id=1   # Bot utiliza o usuário ID 1
        )
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    return user
