"""Router para endpoints internos de usuários."""

from fastapi import APIRouter, Depends, status

from app.modules.users.deps import UserServiceDep, UserByIDInQueryDep
from app.modules.users.schemas import (
    UserPaginated,
    QueryUsers,
    UserRead,
    UserUpdate,
    UserSearchParams,
)

router = APIRouter()


@router.get("/", response_model=UserPaginated)
async def list_users(
    service: UserServiceDep,
    query: QueryUsers = Depends(),
):
    """Lista todos os usuários."""

    return await service.get_paginated(
        filters=query,
        page=query.page,
        page_size=query.page_size,
    )


@router.get("/find", response_model=UserRead)
async def find_user(
    service: UserServiceDep,
    query: UserSearchParams = Depends(),
):
    """Encontra um usuário por telefone ou email."""

    return await service.find(
        search=query,
    )


@router.get("/{user_id}", response_model=UserRead)
async def get_user_by_id(
    user_id: int,
    service: UserServiceDep,
):
    """Obtém os dados de um usuário pelo ID."""

    return await service.get_by_id(
        user_id=user_id,
    )


@router.put("/{user_id}", response_model=UserRead)
async def update(
    user_update: UserUpdate,
    user: UserByIDInQueryDep,
    service: UserServiceDep,
):
    """Atualiza os dados de um usuário pelo ID."""

    return await service.update(
        user=user,
        user_update=user_update,
    )


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete(
    user_id: int,
    service: UserServiceDep,
):
    """Deleta um usuário pelo ID."""

    await service.delete_by_id(user_id=user_id)


@router.post("/{user_id}/activate", response_model=UserRead)
async def activate_user(
    user: UserByIDInQueryDep,
    service: UserServiceDep,
):
    """Ativa um usuário pelo ID."""

    return await service.activate(user=user)


@router.post("/{user_id}/deactivate", response_model=UserRead)
async def deactivate_user(
    user: UserByIDInQueryDep,
    service: UserServiceDep,
):
    """Desativa um usuário pelo ID."""

    return await service.deactivate(user=user)
