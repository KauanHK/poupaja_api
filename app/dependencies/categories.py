from typing import Annotated

from fastapi import Depends

from app.dependencies.db import DBSession
from app.repositories.category import CategoryRepository
from app.services.categories import CategoryService
from app.dependencies.auth import (
    BotOrAdminUserDep,
    BotOrUserDep,
)


def get_category_repository(db: DBSession) -> CategoryRepository:
    """Factory para criar CategoryRepository."""
    return CategoryRepository(db)


def get_category_service(
    category_repo: CategoryRepository = Depends(get_category_repository),
) -> CategoryService:
    """Factory para criar CategoryService."""
    return CategoryService(category_repo)


def get_logged_user_category_service(
    _: BotOrUserDep,
    category_service: CategoryService = Depends(get_category_service),
) -> CategoryService:
    """Factory para criar CategoryService para usuários logados."""
    return category_service


def get_bot_or_admin_category_service(
    _: BotOrAdminUserDep,
    category_service: CategoryService = Depends(get_category_service),
) -> CategoryService:
    """Factory para criar CategoryService para bots ou administradores."""
    return category_service


CategoryServiceDep = Annotated[CategoryService, Depends(get_category_service)]

BotOrAdminCategoryServiceDep = Annotated[
    CategoryService,
    Depends(get_bot_or_admin_category_service),
]

BotOrUserCategoryServiceDep = Annotated[
    CategoryService,
    Depends(get_logged_user_category_service),
]
