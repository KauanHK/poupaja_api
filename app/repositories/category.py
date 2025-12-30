"""Repository para operações com categorias de transação."""

from typing import Sequence
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, Select, func

from app.repositories.base import BaseRepository
from app.models.categories import TransactionCategory
from app.schemas.categories import CategoryCreate, QueryCategories
from app.core.exceptions import NotFound


class CategoryRepository(BaseRepository[TransactionCategory]):
    """Repository para operações com categorias."""

    def __init__(self, db: AsyncSession) -> None:
        super().__init__(db, TransactionCategory)

    async def get_list(
        self,
        filters: QueryCategories | None = None,
        limit: int | None = None,
        offset: int = 0,
    ) -> Sequence[TransactionCategory]:
        """
        Obtém lista de categorias com filtros e paginação.

        Args:
            filters: Filtros para aplicar na consulta.
            limit: Número máximo de registros.
            offset: Número de registros a pular.

        Returns:
            Sequence[TransactionCategory]: Lista de categorias.
        """

        base_stmt = select(TransactionCategory).order_by(
            TransactionCategory.name.asc()
        )

        if filters:
            base_stmt = self._apply_filters(base_stmt, filters)

        if limit is not None:
            base_stmt = base_stmt.limit(limit)
        if offset > 0:
            base_stmt = base_stmt.offset(offset)

        result = await self.db.execute(base_stmt)
        return result.scalars().all()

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

        category = await self.db.get(TransactionCategory, category_id)
        if category is None:
            raise NotFound(f"Category with id {category_id} not found")
        return category

    async def get_by_name(self, name: str) -> TransactionCategory | None:
        """
        Busca categoria por nome.

        Args:
            name: Nome da categoria.

        Returns:
            TransactionCategory | None: Categoria ou None se não existir.
        """
        stmt = select(TransactionCategory).where(
            TransactionCategory.name.ilike(name)
        )
        result = await self.db.execute(stmt)
        return result.scalars().first()

    async def get_by_type(
        self,
        category_type: str,
        limit: int | None = None,
    ) -> Sequence[TransactionCategory]:
        """
        Busca categorias por tipo.

        Args:
            category_type: Tipo da categoria (income/expense).
            limit: Número máximo de registros.

        Returns:
            Sequence[TransactionCategory]: Lista de categorias do tipo.
        """
        stmt = (
            select(TransactionCategory)
            .where(TransactionCategory.type == category_type)
            .order_by(TransactionCategory.name.asc())
        )

        if limit:
            stmt = stmt.limit(limit)

        result = await self.db.execute(stmt)
        return result.scalars().all()

    async def create(self, data: CategoryCreate) -> TransactionCategory:
        """
        Cria uma categoria.

        Args:
            data: Dados da categoria.

        Returns:
            TransactionCategory: Categoria criada.
        """

        print(type(data))
        return await self.create_from_schema(data)

    async def update(self, category: TransactionCategory) -> TransactionCategory:
        """
        Atualiza uma categoria.

        Args:
            category: Categoria com dados atualizados.

        Returns:
            TransactionCategory: Categoria atualizada.
        """
        await self.db.commit()
        await self.db.refresh(category)
        return category

    async def delete_by_id(self, category_id: int) -> None:
        """
        Deleta uma categoria por ID.

        Args:
            category_id: ID da categoria.

        Raises:
            NotFound: Se categoria não existe.
        """
        category = await self.get_by_id(category_id)
        await self.db.delete(category)
        await self.db.commit()

    async def count(self, filters: QueryCategories | None = None) -> int:
        """
        Conta total de categorias.

        Args:
            filters: Filtros opcionais.

        Returns:
            int: Total de categorias.
        """

        stmt = select(func.count(TransactionCategory.id))

        if filters:
            stmt = self._apply_filters(stmt, filters)

        result = await self.db.execute(stmt)
        return result.scalar() or 0

    def _apply_filters(
        self,
        base_stmt: Select,
        filters: QueryCategories,
    ) -> Select:
        """
        Aplica filtros à query.

        Args:
            base_stmt: Statement SQL base.
            filters: Filtros a aplicar.

        Returns:
            Select: Statement com filtros aplicados.
        """
        if filters.type is not None:
            base_stmt = base_stmt.where(TransactionCategory.type == filters.type)

        if filters.name_contains is not None:
            base_stmt = base_stmt.where(
                TransactionCategory.name.ilike(f"%{filters.name_contains}%")
            )

        return base_stmt
