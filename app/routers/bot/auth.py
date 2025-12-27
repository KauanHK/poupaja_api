from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User
from app.schemas.user import UserCreate, UserRead
from app.services.user_service import create_user
from app.db.session import get_db
from app.dependencies.bot import get_bot_user

router = APIRouter()


@router.post("/register", response_model=UserRead, status_code=status.HTTP_201_CREATED)
async def register(
    user_in: UserCreate,
    bot: User = Depends(get_bot_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Registra um usuário.

    Args:
        user_in (UserCreate): Dados do usuário a ser registrado.
        db (AsyncSession, optional): Sessão do banco de dados. Padrão é Depends(get_db).
    """

    return await create_user(
        db=db,
        user_in=user_in,
        current_user=bot
    )
