from fastapi import APIRouter, Depends

from app.models.user import User
from app.schemas.user import UserRead
from app.services.user_service import get_current_user

router = APIRouter()


@router.get("/me", response_model=UserRead)
async def read_me(
    user: User = Depends(get_current_user),
):
    """
    Obtém os dados do usuário atual.

    Args:
        user (User, optional): Usuário atual. Padrão é Depends(get_current_user).
        db (AsyncSession, optional): Sessão do banco de dados. Padrão é Depends(get_db).
    """

    return user
