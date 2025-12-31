"""Service para lógica de negócio de usuários."""

import asyncio
from typing import Sequence

from app.repositories.users import UserRepository
from app.models.user import User
from app.schemas.user import (
    UserCreate,
    QueryUsers,
    UserSearchParams,
)
from app.core.exceptions import (
    UserAlreadyExists,
)


class UserService:
    """Service para operações de negócio com usuários."""

    def __init__(self, user_repo: UserRepository) -> None:
        self.repo = user_repo

    async def get_paginated(
        self,
        filters: QueryUsers | None = None,
        page: int = 1,
        page_size: int = 20,
    ) -> dict:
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

        skip = (page - 1) * page_size

        total, categories = await asyncio.gather(
            self.repo.count(filters),
            self.repo.get_all(
                filters=filters,
                limit=page_size,
                skip=skip,
            )
        )

        total_pages = (total + page_size - 1) // page_size if total > 0 else 0

        return {
            'items': list(categories),
            'total': total,
            'page': page,
            'page_size': page_size,
            'total_pages': total_pages,
        }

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
        """
        Cria um novo usuário com validações.

        Args:
            data: Dados do usuário.

        Returns:
            User: Usuário criado.

        Raises:
            ValidationError: Se dados inválidos.
            AlreadyExists: Se usuário já existe.
        """

        existing = await self.repo.get_by_name(data.name)
        if existing:
            raise AlreadyExists(
                f"User with name '{data.name}' already exists"
            )

        return await self.repo.create_from_schema(data)
    
    async def update(
        self,
        user: User,
        user_update: UserCreate,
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
        search: UserSearchParams,
    ) -> Sequence[User]:
        """
        Busca usuários por termo no nome.

        Args:
            search_term: Termo a buscar.
            limit: Máximo de resultados.

        Returns:
            Sequence[User]: Usuários encontrados.
        """

        return await self.repo.find(
            **search.model_dump(exclude_unset=True)   
        )
