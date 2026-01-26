"""Service para lógica de negócio de categorias."""

from pydantic import TypeAdapter

from app.modules.categories.repository import CategoryRepository
from app.modules.categories.schemas import (
    CategoryCreate,
    CategoryRead,
    PaginatedCategories,
    QueryCategories,
)
from app.modules.categories.model import TransactionCategory
from app.modules.types import TransactionType
from app.core.exceptions import (
    AlreadyExists,
)

category_read_adapter = TypeAdapter(list[CategoryRead])


class CategoryService:
    """Service para operações de negócio com categorias."""

    def __init__(self, category_repo: CategoryRepository):
        self.category_repo = category_repo

    async def paginate(
        self,
        page: int,
        page_size: int,
        filters: QueryCategories | None = None,
    ) -> PaginatedCategories:
        """
        Retorna categorias paginadas.

        Args:
            filters: Filtros opcionais.
            page: Número da página.
            page_size: Itens por página.

        Returns:
            PaginatedCategories: Categorias paginadas.
        """

        total = await self.category_repo.count(filters)
        categories = await self.category_repo.fetch_page(
            page_size=page_size,
            page=page,
            filters=filters,
        )

        return PaginatedCategories(
            items=category_read_adapter.validate_python(categories),
            total=total,
            page=page,
            page_size=page_size,
        )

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
    
    async def get_by_name(
        self,
        name: str,
    ) -> TransactionCategory:
        """
        Obtém uma categoria por nome.

        Args:
            name: Nome da categoria.

        Returns:
            TransactionCategory: Categoria encontrada.

        Raises:
            NotFound: Se categoria não existe.
        """

        return await self.category_repo.get_by_name(name)

    async def get_by_type(
        self,
        category_type: TransactionType,
    ) -> list[TransactionCategory]:
        """
        Lista categorias de um tipo específico.

        Args:
            category_type: Tipo (income ou expense).

        Returns:
            list[TransactionCategory]: Categorias do tipo.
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
            AlreadyExists: Se categoria já existe.
        """

        existing = await self.category_repo.get_by_name(data.name)
        if existing:
            raise AlreadyExists(f"Category with name '{data.name}' already exists")

        return await self.category_repo.create(data)

    async def delete(self, category: TransactionCategory) -> None:
        """
        Deleta uma categoria.

        Args:
            category: Categoria a ser deletada.

        Raises:
            NotFound: Se categoria não existe.
        """
        await self.category_repo.delete(category)
