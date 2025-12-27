from select import select
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User
from app.schemas.user import UserRead, UserUpdate, UserSearchParams
from app.db.session import get_db
from app.services.user_service import (
    get_users,
    get_user,
    get_user_by_query,
    update_user,
    delete_user,
    Filters as UserFilters,
)

from app.dependencies.bot import get_bot_user
from app.dependencies.user import get_valid_user

router = APIRouter()


@router.get('/', response_model=list[UserRead])
async def list_users(
    bot: User = Depends(get_bot_user),
    db: AsyncSession = Depends(get_db),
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
        filters=UserFilters(
            phone=phone,
            email=email,
            is_admin=is_admin,
            is_verified=is_verified,
            is_active=is_active,
        )
    )


@router.get('/find', response_model=UserRead)
async def find_user(
    db: AsyncSession = Depends(get_db),
    bot: User = Depends(get_bot_user),
    query: UserSearchParams = Depends(),
):
    """
    Encontra um usuário por telefone ou email.

    Args:
        db (AsyncSession, optional): Sessão do banco de dados. Padrão é Depends(get_db).
    """

    return await get_user_by_query(
        db=db,
        query=query,
    )


@router.get('/{user_id}', response_model=UserRead)
async def get_user_by_id(
    user_id: int,
    bot: User = Depends(get_bot_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Obtém os dados de um usuário pelo ID.

    Args:
        user_id (int): ID do usuário.
        db (AsyncSession, optional): Sessão do banco de dados. Padrão é Depends(get_db).
    """
    return await get_user(
        db=db,
        user_id=user_id,
    )


@router.delete('/{user_id}', status_code=status.HTTP_200_OK)
async def delete(
    user_id: int,
    bot: User = Depends(get_bot_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Deleta um usuário pelo ID.

    Args:
        user_id (int): ID do usuário a ser deletado.
        db (AsyncSession, optional): Sessão do banco de dados. Padrão é Depends(get_db).
        current_user_id (int, optional): ID do usuário atual. Padrão é Depends(get_current_user_id).
    """

    await delete_user(
        db=db,
        user_id=user_id,
    )
    return {"detail": "User deleted successfully"}


@router.put('/{user_id}', response_model=UserRead)
async def update(
    user_update: UserUpdate,
    bot: User = Depends(get_bot_user),
    user: User = Depends(get_valid_user),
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
