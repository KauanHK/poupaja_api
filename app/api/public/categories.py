"""Router para endpoints de categorias."""

from fastapi import APIRouter, Depends

from app.modules.categories.schemas import (
    CategoryRead,
    QueryCategories,
    PaginatedCategories,
)
from app.modules.categories.deps import CategoryServiceDep

router = APIRouter()


@router.get("/", response_model=PaginatedCategories)
async def list_categories(
    service: CategoryServiceDep,
    query: QueryCategories = Depends(),
):
    """Lista todas as categorias de transação."""

    return await service.get_categories_paginated(
        filters=query,
        page_size=query.page_size,
        page=query.page,
    )


@router.get("/{cat_id}", response_model=CategoryRead)
async def get_category(
    cat_id: int,
    service: CategoryServiceDep,
):
    """Obtém uma categoria de transação."""

    return await service.get_by_id(
        category_id=cat_id,
    )
