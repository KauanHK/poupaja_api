from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.services.users import UserService
from app.models.user import User
from app.schemas.user import (
    UserRead,
    UserUpdate,
    UserSearchParams,
    QueryUsers,
)
from app.dependencies.user import get_valid_user, get_logged_user
from app.dependencies.auth import get_bot_or_current_admin_user
from app.dependencies.services import UserServiceDep

router = APIRouter()


@router.get('/', response_model=list[UserRead])
async def list_users(
    _: User = Depends(get_bot_or_current_admin_user),
    query: QueryUsers = Depends(),
    service: UserServiceDep = None,
):
    """
    Lista todos os usuários.

    Args:
        db (AsyncSession, optional): Sessão do banco de dados. Padrão é Depends(get_db).
    """

    return await service.get_paginated(
        filters=query,
        page=query.page,
        page_size=query.page_size,
    )


@router.get('/me', response_model=UserRead)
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
    _: User = Depends(get_bot_or_current_admin_user),
    query: UserSearchParams = Depends(),
    service: UserServiceDep = None,
):
    """
    Encontra um usuário por telefone ou email.

    Args:
        db (AsyncSession, optional): Sessão do banco de dados. Padrão é Depends(get_db).
    """

    return await service.find(
        search=query,
    )


@router.get('/{user_id}', response_model=UserRead)
async def get_user_by_id(
    user_id: int,
    _: User = Depends(get_bot_or_current_admin_user),
    service: UserServiceDep = None,
):
    """
    Obtém os dados de um usuário pelo ID.

    Args:
        user_id (int): ID do usuário.
    """

    return await service.get_by_id(
        user_id=user_id,
    )


@router.put('/{user_id}', response_model=UserRead)
async def update(
    user_update: UserUpdate,
    _: User = Depends(get_bot_or_current_admin_user),
    user: User = Depends(get_valid_user),
    service: UserServiceDep = None,
):
    """
    Atualiza os dados de um usuário pelo ID.
    """

    return await service.update(
        user=user,
        user_update=user_update,
    )


@router.delete('/{user_id}', status_code=status.HTTP_200_OK)
async def delete(
    user_id: int,
    _: User = Depends(get_bot_or_current_admin_user),
    service: UserServiceDep = None,
):
    """
    Deleta um usuário pelo ID.

    Args:
        user_id (int):
            ID do usuário a ser deletado.
        db (AsyncSession, optional):
            Sessão do banco de dados. Padrão é Depends(get_db).
        current_user_id (int, optional):
            ID do usuário atual. Padrão é Depends(get_current_user_id).
    """

    await service.delete_by_id(
        user_id=user_id,
    )
    return {'detail': 'User deleted successfully'}
