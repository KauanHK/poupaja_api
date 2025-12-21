from fastapi import APIRouter, Depends, HTTPException, status

from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas.user import UserRead
from app.db.session import get_db
from app.services.auth_service import verify_bot_access
from app.services.user_service import (
    get_user_by_id,
    delete_user,
)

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


@router.delete('/{user_id}', status_code=status.HTTP_200_OK)
async def delete(
    user_id: int,
    db: AsyncSession = Depends(get_db),
    _: None = Depends(verify_bot_access),
):
    """
    Deleta um usuário pelo ID.

    Args:
        user_id (int): ID do usuário a ser deletado.
        db (AsyncSession, optional): Sessão do banco de dados. Padrão é Depends(get_db).
        current_user_id (int, optional): ID do usuário atual. Padrão é Depends(get_current_user_id).
    """

    exists = await delete_user(
        db=db,
        user_id=user_id,
    )
    if not exists:
        raise HTTPException(status_code=404, detail="User not found")

    return {"detail": "User deleted successfully"}
