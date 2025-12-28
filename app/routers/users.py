from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.services import user_service
from app.models.user import User
from app.schemas.user import UserRead, UserUpdate, UserSearchParams
from app.dependencies.user import (
    get_current_user,
    get_valid_user,
    get_logged_user
)
from app.dependencies.auth import get_bot_or_current_admin_user

router = APIRouter()


@router.get('/', response_model=list[UserRead])
async def list_users(
    user: User = Depends(get_bot_or_current_admin_user),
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
    
    return await user_service.get_users(
        db=db,
        filters=user_service.Filters(
            phone=phone,
            email=email,
            is_admin=is_admin,
            is_verified=is_verified,
            is_active=is_active,
        )
    )


@router.get("/me", response_model=UserRead)
async def read_me(
    user: User = Depends(get_logged_user),
):
    """
    Obtém os dados do usuário atual.

    Args:
        user (User, optional): Usuário atual. Padrão é Depends(get_current_user).
        db (AsyncSession, optional): Sessão do banco de dados. Padrão é Depends(get_db).
    """

    return user


@router.get('/find', response_model=UserRead)
async def find_user(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_bot_or_current_admin_user),
    query: UserSearchParams = Depends(),
):
    """
    Encontra um usuário por telefone ou email.

    Args:
        db (AsyncSession, optional): Sessão do banco de dados. Padrão é Depends(get_db).
    """

    return await user_service.get_user_by_query(
        db=db,
        query=query,
    )


@router.get('/{user_id}', response_model=UserRead)
async def get_user_by_id(
    user_id: int,
    user: User = Depends(get_bot_or_current_admin_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Obtém os dados de um usuário pelo ID.

    Args:
        user_id (int): ID do usuário.
        db (AsyncSession, optional): Sessão do banco de dados. Padrão é Depends(get_db).
    """
    return await user_service.get_user(
        db=db,
        user_id=user_id,
    )


@router.put('/{user_id}', response_model=UserRead)
async def update(
    user_update: UserUpdate,
    bot_or_admin: User = Depends(get_bot_or_current_admin_user),
    user: User = Depends(get_valid_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Atualiza os dados de um usuário pelo ID.
    """

    return await user_service.update_user(
        user=user,
        user_update=user_update,
        db=db,
    )


@router.delete('/{user_id}', status_code=status.HTTP_200_OK)
async def delete(
    user_id: int,
    user: User = Depends(get_bot_or_current_admin_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Deleta um usuário pelo ID.

    Args:
        user_id (int): ID do usuário a ser deletado.
        db (AsyncSession, optional): Sessão do banco de dados. Padrão é Depends(get_db).
        current_user_id (int, optional): ID do usuário atual. Padrão é Depends(get_current_user_id).
    """

    await user_service.delete_user(
        db=db,
        user_id=user_id,
    )
    return {"detail": "User deleted successfully"}

