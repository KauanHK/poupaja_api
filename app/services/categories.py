"""Service para lógica de negócio de categorias."""

import asyncio
from typing import Sequence

from app.repositories.category import CategoryRepository
from app.schemas.categories import (
    CategoryCreate,
    QueryCategories,
)
from app.models.categories import TransactionCategory
from app.models.transaction_type import TransactionType
from app.core.exceptions import (
    ValidationError,
    CategoryAlreadyExists,
)


class CategoryService:
    """Service para operações de negócio com categorias."""

    def __init__(self, category_repo: CategoryRepository):
        self.category_repo = category_repo

    async def get_categories_paginated(
        self,
        filters: QueryCategories | None = None,
        page: int = 1,
        page_size: int = 20,
    ) -> dict:
        """
        Retorna categorias paginadas.

        Args:
            filters: Filtros opcionais.
            page: Número da página.
            page_size: Itens por página.

        Returns:
            dict: {items, total, page, page_size, total_pages}
        """

        if page < 1:
            page = 1
        if page_size < 1 or page_size > 100:
            page_size = 20

        offset = (page - 1) * page_size

        categories, total = await asyncio.gather(
            self.category_repo.get_list(
                filters=filters,
                limit=page_size,
                offset=offset,
            ),
            self.category_repo.count(filters),
        )

        total_pages = (total + page_size - 1) // page_size if total > 0 else 0

        return {
            "items": list(categories),
            "total": total,
            "page": page,
            "page_size": page_size,
            "total_pages": total_pages,
        }

    async def get_by_id(self, category_id: int) -> TransactionCategory:
        """
        Obtém uma categoria por ID.

        Args:
            category_id: ID da categoria.

        Returns:
            TransactionCategory: Categoria encontrada.

        Raises:
            NotFound: Se categoria não existe.
        """

        return await self.category_repo.get_by_id(category_id)

    async def get_by_type(
        self,
        category_type: TransactionType,
    ) -> Sequence[TransactionCategory]:
        """
        Lista categorias de um tipo específico.

        Args:
            category_type: Tipo (income ou expense).

        Returns:
            Sequence[TransactionCategory]: Categorias do tipo.
        """

        return await self.category_repo.get_by_type(category_type.value)

    async def create(
        self,
        data: CategoryCreate,
    ) -> TransactionCategory:
        """
        Cria uma nova categoria com validações.

        Args:
            data: Dados da categoria.

        Returns:
            TransactionCategory: Categoria criada.

        Raises:
            ValidationError: Se dados inválidos.
            CategoryAlreadyExists: Se categoria já existe.
        """

        # Validação 1: Nome não pode estar vazio
        if not data.name or not data.name.strip():
            raise ValidationError("Category name cannot be empty")

        # Validação 2: Nome deve ser único
        existing = await self.category_repo.get_by_name(data.name)
        if existing:
            raise CategoryAlreadyExists(
                f"Category with name '{data.name}' already exists"
            )

        # Validação 3: Tipo deve ser válido
        if data.type not in [TransactionType.INCOME, TransactionType.EXPENSE]:
            raise ValidationError(
                f"Invalid type. Must be '{TransactionType.INCOME}' or '{TransactionType.EXPENSE}'"
            )

        # Cria categoria
        return await self.category_repo.create(data)

    async def delete(self, category_id: int) -> None:
        """
        Deleta uma categoria.

        Args:
            category_id: ID da categoria.

        Raises:
            NotFound: Se categoria não existe.
        """
        await self.category_repo.delete_by_id(category_id)

    async def search(
        self,
        search_term: str,
        limit: int = 50,
    ) -> Sequence[TransactionCategory]:
        """
        Busca categorias por termo no nome.

        Args:
            search_term: Termo a buscar.
            limit: Máximo de resultados.

        Returns:
            Sequence[TransactionCategory]: Categorias encontradas.
        """
        filters = QueryCategories(name_contains=search_term)
        return await self.category_repo.get_list(
            filters=filters,
            limit=limit,
        )
