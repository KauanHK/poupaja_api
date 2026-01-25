"""Repository para operações com categorias de transação."""

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, Select, func

from app.common.session_manager import SessionManager
from app.core.exceptions import NotFound
from app.common.paginator import Paginator
from app.modules.categories.model import TransactionCategory
from app.modules.categories.schemas import CategoryCreate, QueryCategories


class CategoryRepository:
    """Repository para operações com categorias."""

    def __init__(
        self,
        session: AsyncSession,
    ) -> None:
        
        self.session = session
        self.session_manager = SessionManager[TransactionCategory](session=session)
        self.paginator = Paginator[TransactionCategory](session=session)

    async def fetch_page(
        self,
        page_size: int,
        page: int,
        filters: QueryCategories | None = None,
    ) -> list[TransactionCategory]:
        """
        Obtém lista de categorias com filtros e paginação.

        Args:
            page_size: Número máximo de registros por página.
            page: Número da página.
            filters: Filtros para aplicar na consulta.

        Returns:
            list[TransactionCategory]: Lista de categorias.
        """

        stmt = select(TransactionCategory).order_by(TransactionCategory.name.asc())

        if filters is not None:
            stmt = self._apply_filters(stmt, filters)
        
        return await self.paginator.fetch_page(
            stmt=stmt,
            page=page,
            page_size=page_size,
        )

    async def count(
        self,
        filters: QueryCategories | None = None,
    ) -> int:
        """
        Conta total de categorias com filtros.

        Args:
            filters: Filtros para aplicar na contagem.

        Returns:
            int: Total de categorias.
        """

        stmt = select(func.count(TransactionCategory.id))

        if filters is not None:
            stmt = self._apply_filters(stmt, filters)

        return await self.paginator.count(stmt)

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

        category = await self.session.get(TransactionCategory, category_id)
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
        stmt = (
            select(TransactionCategory)
            .where(TransactionCategory.name.ilike(name))
        )
        result = await self.session.execute(stmt)
        return result.scalars().first()

    async def get_by_type(
        self,
        category_type: str,
        limit: int | None = None,
    ) -> list[TransactionCategory]:
        """
        Busca categorias por tipo.

        Args:
            category_type: Tipo da categoria (income/expense).
            limit: Número máximo de registros.

        Returns:
            list[TransactionCategory]: Lista de categorias do tipo.
        """
        stmt = (
            select(TransactionCategory)
            .where(TransactionCategory.type == category_type)
            .order_by(TransactionCategory.name.asc())
        )

        if limit:
            stmt = stmt.limit(limit)

        result = await self.session.execute(stmt)
        return list(result.scalars().all())
    
    async def create(
        self,
        category_create: CategoryCreate,
    ) -> TransactionCategory:
        """
        Cria uma nova categoria.

        Args:
            category_create: Dados para criação da categoria.

        Returns:
            TransactionCategory: Categoria criada.
        """

        category = TransactionCategory(**category_create.model_dump())
        self.session_manager.add(category)
        await self.session_manager.flush()
        return category

    async def update(self, category: TransactionCategory) -> None:
        """
        Atualiza uma categoria.

        Args:
            category: Categoria com dados atualizados.

        Returns:
            None
        """
        await self.session_manager.refresh(category)

    async def delete(self, category: TransactionCategory | int) -> None:
        """
        Deleta uma categoria por ID.

        Args:
            category_id: ID da categoria.

        Raises:
            NotFound: Se categoria não existe.
        """

        if isinstance(category, int):
            category = await self.get_by_id(category)
        await self.session_manager.delete(category)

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
