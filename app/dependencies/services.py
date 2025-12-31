"""Dependências para injeção de services e repositories."""

from typing import Annotated
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.repositories.category import CategoryRepository
from app.repositories.transaction import TransactionRepository
from app.repositories.users import UserRepository
from app.services.categories import CategoryService
from app.services.transaction import TransactionService
from app.services.users import UserService

DBSession = Annotated[AsyncSession, Depends(get_db)]


def get_user_repository(db: DBSession) -> UserRepository:
    """Factory para criar UserRepository."""
    return UserRepository(db)


def get_transaction_repository(db: DBSession) -> TransactionRepository:
    """Factory para criar TransactionRepository."""
    return TransactionRepository(db)


def get_category_repository(db: DBSession) -> CategoryRepository:
    """Factory para criar CategoryRepository."""
    return CategoryRepository(db)


def get_user_service(
    user_repo: UserRepository = Depends(get_user_repository),
) -> UserService:
    """Factory para criar UserService."""
    return UserService(user_repo)


def get_transaction_service(
    transaction_repo: TransactionRepository = Depends(get_transaction_repository),
) -> TransactionService:
    """Factory para criar TransactionService."""
    return TransactionService(transaction_repo)


def get_category_service(
    category_repo: CategoryRepository = Depends(get_category_repository),
) -> CategoryService:
    """Factory para criar CategoryService."""
    return CategoryService(category_repo)


TransactionServiceDep = Annotated[
    TransactionService,
    Depends(get_transaction_service)
]

CategoryServiceDep = Annotated[
    CategoryService,
    Depends(get_category_service)
]

UserServiceDep = Annotated[
    UserService,
    Depends(get_user_service)
]
