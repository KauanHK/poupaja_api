"""
Testes do repositório de categorias.
"""

import pytest
from unittest.mock import AsyncMock, MagicMock, create_autospec

from sqlalchemy import Select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFound
from app.modules.categories.model import TransactionCategory
from app.modules.categories.repository import CategoryRepository
from app.modules.categories.schemas import CategoryCreate, QueryCategories
from app.common.session_manager import SessionManager
from app.common.paginator import Paginator


@pytest.fixture
def session_mock() -> AsyncSession:
    return create_autospec(AsyncSession, instance=True)


@pytest.fixture
def repository(session_mock: AsyncSession) -> CategoryRepository:
    repo = CategoryRepository(session=session_mock)

    # Mocka dependências internas com autospec (autocomplete garantido)
    repo.session_manager = create_autospec(
        SessionManager[TransactionCategory],
        instance=True,
    )
    repo.paginator = create_autospec(
        Paginator[TransactionCategory],
        instance=True,
    )

    return repo


@pytest.mark.asyncio
async def test_fetch_page_without_filters(repository: CategoryRepository):
    categories = [TransactionCategory(id=1, name="Food")]

    repository.paginator.fetch_page = AsyncMock(return_value=categories)

    result = await repository.fetch_page(page=1, page_size=10)

    repository.paginator.fetch_page.assert_awaited_once()
    assert result == categories


@pytest.mark.asyncio
async def test_fetch_page_with_filters(repository: CategoryRepository):
    categories = [TransactionCategory(id=1, name="Salary")]
    filters = QueryCategories(type="income")

    repository.paginator.fetch_page = AsyncMock(return_value=categories)

    result = await repository.fetch_page(
        page=1,
        page_size=10,
        filters=filters,
    )

    repository.paginator.fetch_page.assert_awaited_once()
    assert result == categories


@pytest.mark.asyncio
async def test_count_without_filters(repository: CategoryRepository):
    repository.paginator.count = AsyncMock(return_value=5)

    total = await repository.count()

    repository.paginator.count.assert_awaited_once()
    assert total == 5


@pytest.mark.asyncio
async def test_count_with_filters(repository: CategoryRepository):
    repository.paginator.count = AsyncMock(return_value=2)

    filters = QueryCategories(name_contains="foo")
    total = await repository.count(filters=filters)

    repository.paginator.count.assert_awaited_once()
    assert total == 2


@pytest.mark.asyncio
async def test_get_by_id_success(
    repository: CategoryRepository, session_mock: AsyncSession
):
    category = TransactionCategory(id=1, name="Food")

    session_mock.get = AsyncMock(return_value=category)

    result = await repository.get_by_id(1)

    session_mock.get.assert_awaited_once_with(TransactionCategory, 1)
    assert result == category


@pytest.mark.asyncio
async def test_get_by_id_not_found(
    repository: CategoryRepository, session_mock: AsyncSession
):
    session_mock.get = AsyncMock(return_value=None)

    with pytest.raises(NotFound):
        await repository.get_by_id(999)


@pytest.mark.asyncio
async def test_get_by_name(repository: CategoryRepository):
    category = TransactionCategory(id=1, name="Food")

    repository.session_manager.scalar_one = AsyncMock(return_value=category)

    result = await repository.get_by_name("Food")

    repository.session_manager.scalar_one.assert_awaited_once()
    assert result == category


@pytest.mark.asyncio
async def test_get_by_type(repository: CategoryRepository):
    categories = [
        TransactionCategory(id=1, name="Salary"),
        TransactionCategory(id=2, name="Bonus"),
    ]

    repository.session_manager.scalars = AsyncMock(return_value=categories)

    result = await repository.get_by_type("income")

    repository.session_manager.scalars.assert_awaited_once()
    assert result == categories


@pytest.mark.asyncio
async def test_create_category(repository: CategoryRepository):
    payload = CategoryCreate(name="Food", type="expense")

    repository.session_manager.add = MagicMock()
    repository.session_manager.flush = AsyncMock()
    repository.session_manager.refresh = AsyncMock()

    category = await repository.create(payload)

    repository.session_manager.add.assert_called_once()
    repository.session_manager.flush.assert_awaited_once()
    repository.session_manager.refresh.assert_awaited_once()

    assert isinstance(category, TransactionCategory)
    assert category.name == "Food"


@pytest.mark.asyncio
async def test_update_category(repository: CategoryRepository):
    category = TransactionCategory(id=1, name="Food")

    repository.session_manager.refresh = AsyncMock()

    await repository.update(category)

    repository.session_manager.refresh.assert_awaited_once_with(category)


@pytest.mark.asyncio
async def test_delete_category(repository: CategoryRepository):
    category = TransactionCategory(id=1, name="Food")

    repository.session_manager.delete = AsyncMock()
    repository.session_manager.flush = AsyncMock()

    await repository.delete(category)

    repository.session_manager.delete.assert_awaited_once_with(category)
    repository.session_manager.flush.assert_awaited_once()


def test_apply_filters(repository: CategoryRepository):
    from sqlalchemy import select

    stmt = select(TransactionCategory)
    filters = QueryCategories(
        type="expense",
        name_contains="foo",
    )

    new_stmt = repository._apply_filters(stmt, filters)

    assert isinstance(new_stmt, Select)
