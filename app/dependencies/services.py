"""Dependências para injeção de services e repositories."""

from typing import Annotated
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.models.user import User
from app.repositories.category import CategoryRepository
from app.repositories.transaction import TransactionRepository
from app.repositories.users import UserRepository
from app.repositories.auth import AuthRepository
from app.services.categories import CategoryService
from app.services.transaction import TransactionService
from app.services.users import UserService
from app.services.auth import AuthService
from app.dependencies.auth import (
    get_bot_or_logged_user,
    get_bot_or_current_admin_user,
)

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


def get_auth_repository(db: DBSession) -> AuthRepository:
    """Factory para criar AuthRepository."""
    return AuthRepository(db=db, model=User)


def get_user_service(
    user_repo: UserRepository = Depends(get_user_repository),
) -> UserService:
    """Factory para criar UserService."""

    return UserService(user_repo)


def get_bot_or_admin_user_service(
    service: UserService = Depends(get_user_service),
    user: User = Depends(get_bot_or_current_admin_user),
) -> UserService:
    """Factory para criar UserService."""

    return service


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


def get_auth_service(
    user_service: UserServiceDep,
    auth_repository: AuthRepository = Depends(get_auth_repository),
) -> AuthService:
    """Factory para criar AuthService."""
    
    return AuthService(user_service=user_service, auth_repository=auth_repository)


def get_bot_or_admin_auth_service(
    service: AuthService = Depends(get_auth_service),
    current_user: User = Depends(get_bot_or_current_admin_user),
) -> AuthService:
    """Factory para criar AuthService com verificação de admin."""
    
    return service


TransactionServiceDep = Annotated[TransactionService, Depends(get_transaction_service)]

CategoryServiceDep = Annotated[CategoryService, Depends(get_category_service)]

UserServiceDep = Annotated[UserService, Depends(get_user_service)]
BotAdminUserServiceDep = Annotated[UserService, Depends(get_bot_or_admin_user_service)]

AuthServiceDep = Annotated[AuthService, Depends(get_auth_service)]
BotAdminAuthServiceDep = Annotated[AuthService, Depends(get_bot_or_admin_auth_service)]
