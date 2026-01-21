"""Service para lógica de negócio de usuários."""

import asyncio
from datetime import datetime

from app.modules.users.repository import UserRepository
from app.modules.users.model import User
from app.modules.users.schemas import (
    UserCreate,
    UserRead,
    UserUpdate,
    UserPaginated,
    QueryUsers,
    UserSearchParams,
)
from app.core.exceptions import (
    AlreadyExists,
    UniqueConstraintViolation,
)


class UserService:
    """Service para operações de negócio com usuários."""

    def __init__(self, user_repo: UserRepository) -> None:
        self.repo = user_repo

    async def get_paginated(
        self,
        filters: QueryUsers,
        page: int = 1,
        page_size: int = 20,
    ) -> UserPaginated:
        """
        Retorna usuários paginados.

        Args:
            filters: Filtros opcionais.
            page: Número da página.
            page_size: Itens por página.

        Returns:
            dict: {items, total, page, page_size, total_pages}
        """

        page = max(page, 1)
        page_size = min(max(page_size, 1), 100)

        total, users = await asyncio.gather(
            self.repo.count(filters),
            self.repo.get_all(
                filters=filters,
                page_size=page_size,
                page=page,
            ),
        )

        items = [UserRead.model_validate(item) for item in users]

        return UserPaginated(
            items=items,
            total=total,
            page=page,
            page_size=page_size,
        )

    async def get_by_id(self, user_id: int) -> User:
        """
        Obtém um usuário por ID.

        Args:
            user_id: ID do usuário.

        Returns:
            User: Usuário encontrado.

        Raises:
            NotFound: Se usuário não existe.
        """

        return await self.repo.get_by_id(user_id)

    async def create(
        self,
        data: UserCreate,
    ) -> User:
        """Utilize o AuthService para registrar usuários."""
        raise NotImplementedError("Utilize o AuthService para registrar usuários.")

    async def update(
        self,
        user: User,
        user_update: UserUpdate,
    ) -> User:
        """
        Atualiza um usuário.

        Args:
            user: Usuário a ser atualizado.
            user_update: Dados para atualização.

        Returns:
            User: Usuário atualizado.
        """

        return await self.repo.update_from_schema(
            obj=user,
            schema=user_update,
        )

    async def delete_by_id(self, user_id: int) -> None:
        """
        Deleta um usuário.

        Args:
            user_id: ID do usuário.

        Raises:
            NotFound: Se usuário não existe.
        """
        await self.repo.delete_by_id(user_id)

    async def find(
        self,
        search: UserSearchParams | None = None,
        **kwargs,
    ) -> User:
        """
        Busca usuários por termo no nome.

        Args:
            search_term: Termo a buscar.
            limit: Máximo de resultados.

        Returns:
            Sequence[User]: Usuários encontrados.
        """

        if search is not None and kwargs:
            raise ValueError("Use apenas um dos parâmetros: search ou kwargs.")

        if search is not None:
            return await self.repo.find(
                **search.model_dump(exclude_unset=True, exclude_none=True)
            )
        return await self.repo.find(**kwargs)

    async def activate(
        self, user: User | int, expiration: datetime | None = None
    ) -> User:
        """
        Ativa a conta do usuário.

        Args:
            user: Usuário a ser ativado.
            expiration: Data de expiração do acesso premium.
        Returns:
            User: Usuário ativado.
        """

        if isinstance(user, int):
            user = await self.repo.get_by_id(user)
        if expiration is not None:
            user.expiration = expiration
        user.activate()
        return await self.repo.update(user)

    async def deactivate(
        self,
        user: User | int,
    ) -> User:
        """
        Desativa a conta do usuário.

        Args:
            user: Usuário a ser desativado.
            expiration: Data de expiração do acesso premium.
        Returns:
            User: Usuário desativado.
        """

        if isinstance(user, int):
            user = await self.repo.get_by_id(user)
        user.deactivate()
        return await self.repo.update(user)
