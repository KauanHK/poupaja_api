from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, Select

from app.models.categories import TransactionCategory
from app.schemas.categories import (
    CategoryCreate,
    QueryCategories,
)
from app.core.exceptions import NotFound


async def get_categories(
    db: AsyncSession,
    filters: QueryCategories,
) -> list[TransactionCategory]:
    """
    Obtém todas as categorias.

    Args:
        db (AsyncSession): Sessão do banco de dados.
        filters (QueryCategories): Filtros para a consulta de categorias.
    """

    base_stmt = select(TransactionCategory).order_by(TransactionCategory.name.asc())
    stmt = _filter_categories_statement(base_stmt=base_stmt, filters=filters)
    res = await db.execute(stmt)
    return res.scalars().all()


async def get_category(
    db: AsyncSession,
    category_id: int,
) -> TransactionCategory | None:
    """
    Obtém uma categoria específica de um usuário.

    Args:
        db (AsyncSession): Sessão do banco de dados.
        category_id (int): ID da categoria a ser obtida.
    """

    stmt = select(TransactionCategory).where(TransactionCategory.id == category_id)
    res = await db.execute(stmt)
    category = res.scalars().first()
    if category is None:
        raise NotFound(f"Category with id {category_id} not found")
    return category


async def create(db: AsyncSession, category_in: CategoryCreate) -> TransactionCategory:
    """
    Cria uma categoria de transação no banco de dados.

    Args:
        db (AsyncSession):
            Sessão do banco de dados.
        category_in (CategoryCreate):
            Dados da categoria de transação a ser criada.
    """

    category = TransactionCategory(
        name=category_in.name,
        type=category_in.type,
        color=category_in.color,
    )

    db.add(category)
    await db.commit()
    await db.refresh(category)
    return await get_category(db, category.id)


async def delete_category(db: AsyncSession, category_id: int) -> None:
    """
    Deleta uma categoria específica de um usuário.

    Args:
        db (AsyncSession): Sessão do banco de dados.
        user_id (int): ID do usuário dono da transação.
        category_id (int): ID da transação a ser deletada.

    Returns:
        bool: True se a transação foi deletada, False se não foi encontrada.
    """

    category = await get_category(db, category_id)
    await db.delete(category)
    await db.commit()


def _filter_categories_statement(base_stmt: Select, filters: QueryCategories) -> Select:
    """
    Aplica filtros a uma declaração de seleção de categorias.

    Args:
        base_stmt (Select): Declaração de seleção inicial.
        filter (Filter): Filtros a serem aplicados.
    """

    conditions = []
    if filters.type is not None:
        conditions.append(TransactionCategory.type == filters.type)

    if not conditions:
        return base_stmt
    return base_stmt.where(*conditions)
