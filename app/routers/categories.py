from fastapi import APIRouter, Depends, status

from app.schemas.categories import (
    CategoryCreate,
    CategoryRead,
    QueryCategories,
    PaginatedCategories,
)
from app.dependencies.categories import (
    BotOrUserCategoryServiceDep,
    BotOrAdminCategoryServiceDep,
)

router = APIRouter()


@router.post("/", response_model=CategoryRead, status_code=status.HTTP_201_CREATED)
async def create_category(
    payload: CategoryCreate,
    service: BotOrAdminCategoryServiceDep,
):
    """
    Cria uma nova categoria de transação.

    Args:
        payload (CategoryCreate): Dados da categoria a ser criada.
        service (CategoryService, optional): Serviço de categoria. Padrão é Depends(get_bot_or_admin_category_service).
    """

    return await service.create(data=payload)


@router.get("/", response_model=PaginatedCategories)
async def list_categories(
    service: BotOrUserCategoryServiceDep,
    query: QueryCategories = Depends(),
):
    """
    lista todas as categorias de transação.

    Args:
        service (CategoryService, optional): Serviço de categoria. Padrão é Depends(get_logged_user_category_service).
    """

    return await service.get_categories_paginated(
        filters=query,
        page_size=query.page_size,
        page=query.page,
    )


@router.get("/{cat_id}", response_model=CategoryRead)
async def get_category(
    cat_id: int,
    service: BotOrUserCategoryServiceDep,
):
    """
    lista uma categoria de transação.

    Args:
        cat_id (int): ID da categoria a ser obtida.
        service (CategoryService, optional): Serviço de categoria. Padrão é Depends(get_logged_user_category_service).
    """

    return await service.get_by_id(
        category_id=cat_id,
    )


@router.delete("/{cat_id}")
async def delete_category(
    cat_id: int,
    service: BotOrAdminCategoryServiceDep,
):
    """
    Deleta uma categoria de transação.

    Args:
        cat_id (int): ID da categoria a ser deletada.
        service (CategoryService, optional): Serviço de categoria. Padrão é Depends(get_bot_or_admin_category_service).
    """

    return await service.delete(
        category_id=cat_id,
    )
