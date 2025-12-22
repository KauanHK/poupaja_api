from select import select
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User
from app.schemas.user import UserRead, UserUpdate
from app.db.session import get_db
from app.services.auth_service import verify_bot_access
from app.services.user_service import (
    get_user_by_id,
    get_users,
    update_user,
    delete_user,
    Filters as UsersFilters,
)

router = APIRouter()


@router.get('/', response_model=list[UserRead])
async def list_users(
    db: AsyncSession = Depends(get_db),
    _: None = Depends(verify_bot_access),
    phone: str | None = None,
    email: str | None = None,
    is_admin: bool | None = None,
    is_verified: bool | None = None,
    is_active: bool | None = None,
):
    """
    Lista todos os usuários.

    Args:
        db (AsyncSession, optional): Sessão do banco de dados. Padrão é Depends(get_db).
    """
    
    return await get_users(
        db=db,
        filters=UsersFilters(
            phone=phone,
            email=email,
            is_admin=is_admin,
            is_verified=is_verified,
            is_active=is_active,
        )
    )


@router.get('/{user_id}', response_model=UserRead)
async def get_user(
    user: User = Depends(get_user_by_id),
    _: None = Depends(verify_bot_access),
):
    """
    Obtém os dados de um usuário pelo ID.

    Args:
        user_id (int): ID do usuário.
        db (AsyncSession, optional): Sessão do banco de dados. Padrão é Depends(get_db).
    """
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


@router.put('/{user_id}', response_model=UserRead)
async def update(
    user_update: UserUpdate,
    user: User = Depends(get_user_by_id),
    _bot_access: None = Depends(verify_bot_access),
    db: AsyncSession = Depends(get_db),
):
    """
    Atualiza os dados de um usuário pelo ID.

    Args:
        user_id (int): ID do usuário a ser atualizado.
    """
    return await update_user(
        user=user,
        user_update=user_update,
        db=db,
    )
