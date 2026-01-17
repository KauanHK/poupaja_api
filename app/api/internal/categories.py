"""Router para endpoints de categorias."""

from fastapi import APIRouter, status

from app.modules.categories.deps import CategoryServiceDep
from app.modules.categories.schemas import (
    CategoryCreate,
    CategoryRead,
)

router = APIRouter()


@router.post("/", response_model=CategoryRead, status_code=status.HTTP_201_CREATED)
async def create_category(
    payload: CategoryCreate,
    service: CategoryServiceDep,
):
    """Cria uma nova categoria de transação."""

    return await service.create(data=payload)


@router.delete("/{cat_id}")
async def delete_category(
    cat_id: int,
    service: CategoryServiceDep,
):
    """Deleta uma categoria de transação."""

    return await service.delete(
        category_id=cat_id,
    )
