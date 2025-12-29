from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas.categories import (
    CategoryCreate,
    CategoryRead,
    QueryCategories,
)
from app.db.session import get_db
from app.models.user import User
from app.services import categories_service
from app.dependencies.services import CategoryServiceDep
from app.dependencies.auth import (
    get_bot_or_current_admin_user,
    get_bot_or_logged_user,
)

router = APIRouter()


@router.post('/', response_model=CategoryRead, status_code=status.HTTP_201_CREATED)
async def create_category(
    payload: CategoryCreate,
    _: User = Depends(get_bot_or_current_admin_user),
    service: CategoryServiceDep = None,
):
    """
    Cria uma nova categoria de transação.

    Args:
        payload (CategoryCreate): Dados da categoria a ser criada.
        db (AsyncSession, optional): Sessão do banco de dados. Padrão é Depends(get_db).
    """

    return await service.create(data=payload)


@router.get('/', response_model=list[CategoryRead])
async def list_categories(
    _: User = Depends(get_bot_or_logged_user),
    service: CategoryServiceDep = None,
    query: QueryCategories = Depends(),
):
    """
    lista todas as categorias de transação.

    Args:
        db (AsyncSession, optional): Sessão do banco de dados. Padrão é Depends(get_db).
    """

    return await service.get_all_categories(
        filters=query,
    )


@router.get('/{cat_id}', response_model=CategoryRead)
async def get_category(
    cat_id: int,
    _: User = Depends(get_bot_or_logged_user),
    service: CategoryServiceDep = None,
):
    """
    lista uma categoria de transação.

    Args:
        cat_id (int): ID da categoria a ser obtida.
        db (AsyncSession, optional): Sessão do banco de dados. Padrão é Depends(get_db).
    """

    return await service.get_by_id(
        category_id=cat_id,
    )


@router.delete('/{cat_id}')
async def delete_category(
    cat_id: int,
    _: User = Depends(get_bot_or_current_admin_user),
    service: CategoryServiceDep = None,
):
    """
    Deleta uma categoria de transação.

    Args:
        cat_id (int): ID da categoria a ser deletada.
        db (AsyncSession, optional): Sessão do banco de dados. Padrão é Depends(get_db).
    """

    return await service.delete(
        category_id=cat_id,
    )
