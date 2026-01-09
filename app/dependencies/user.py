from typing import Annotated

from fastapi import Depends
from fastapi.security import HTTPBearer

from app.models.users import User
from app.repositories.users import UserRepository
from app.services.users import UserService
from app.dependencies.db import DBSession

auth_scheme = HTTPBearer(auto_error=False)


def get_user_repository(db: DBSession) -> UserRepository:
    """Factory para criar UserRepository."""
    return UserRepository(db)


def get_user_service(
    user_repo: UserRepository = Depends(get_user_repository),
) -> UserService:
    """Factory para criar UserService."""
    return UserService(user_repo)


async def get_user_by_id_in_query(
    user_id: int,
    service: UserServiceDep,
) -> User:
    """
    Obtém um usuário pelo seu ID.

    Args:
        user_id (int): ID do usuário a ser obtido.
        service (UserService, optional): Serviço de usuário. Padrão é Depends(get_user_service).
    """

    return await service.get_by_id(
        user_id=user_id,
    )


UserServiceDep = Annotated[UserService, Depends(get_user_service)]
UserByIDInQueryDep = Annotated[User, Depends(get_user_by_id_in_query)]
