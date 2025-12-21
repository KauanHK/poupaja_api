from fastapi import APIRouter, Depends

from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas.user import UserRead
from app.db.session import get_db
from app.services.user_service import get_user_by_id, get_current_user_id

router = APIRouter()


@router.get("/me", response_model=UserRead)
async def read_me(
    user_id: int = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db)
):
    """
    Obtém os dados do usuário atual.

    Args:
        user_id (int, optional): ID do usuário atual. Padrão é Depends(get_current_user_id).
        db (AsyncSession, optional): Sessão do banco de dados. Padrão é Depends(get_db).
    """

    user = await get_user_by_id(db, user_id)
    return user


@router.get('/{user_id}', response_model=UserRead)
async def get_user(
    user_id: int,
    db: AsyncSession = Depends(get_db)
):
    """
    Obtém os dados de um usuário pelo ID.

    Args:
        user_id (int): ID do usuário.
        db (AsyncSession, optional): Sessão do banco de dados. Padrão é Depends(get_db).
    """

    return await get_user_by_id(db, user_id)
