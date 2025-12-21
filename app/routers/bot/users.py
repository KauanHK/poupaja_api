from fastapi import APIRouter, Depends, HTTPException

from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas.user import UserRead
from app.db.session import get_db
from app.services.user_service import get_user_by_id
from app.services.auth_service import verify_bot_access

router = APIRouter()


@router.get('/{user_id}', response_model=UserRead)
async def get_user(
    user_id: int,
    db: AsyncSession = Depends(get_db),
    _: None = Depends(verify_bot_access),
):
    """
    Obtém os dados de um usuário pelo ID.

    Args:
        user_id (int): ID do usuário.
        db (AsyncSession, optional): Sessão do banco de dados. Padrão é Depends(get_db).
    """

    user = await get_user_by_id(db, user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return user
