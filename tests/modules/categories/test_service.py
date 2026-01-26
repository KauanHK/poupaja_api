"""
Testes do service de categorias.
"""

import pytest
from unittest.mock import AsyncMock, create_autospec

from app.modules.categories.service import CategoryService
from app.modules.categories.repository import CategoryRepository
from app.modules.categories.schemas import (
    CategoryCreate,
    QueryCategories,
)
from app.modules.categories.model import TransactionCategory
from app.modules.types import TransactionType
from app.core.exceptions import AlreadyExists


@pytest.fixture
def category_repo():
    return create_autospec(CategoryRepository, instance=True)


@pytest.fixture
def service(category_repo):
    return CategoryService(category_repo=category_repo)


@pytest.mark.asyncio
async def test_paginate_success(service, category_repo):
    categories = [
        TransactionCategory(id=1, name="Food", type="expense"),
        TransactionCategory(id=2, name="Salary", type="income"),
    ]

    category_repo.count = AsyncMock(return_value=2)
    category_repo.fetch_page = AsyncMock(return_value=categories)

    filters = QueryCategories(type="expense")

    result = await service.paginate(
        page=1,
        page_size=10,
        filters=filters,
    )

    category_repo.count.assert_awaited_once_with(filters)
    category_repo.fetch_page.assert_awaited_once_with(
        page=1,
        page_size=10,
        filters=filters,
    )

    assert result.total == 2
    assert result.page == 1
    assert result.page_size == 10
    assert len(result.items) == 2
    assert result.items[0].name == "Food"


@pytest.mark.asyncio
async def test_get_by_id(service, category_repo):
    category = TransactionCategory(id=1, name="Food", type="expense")
    category_repo.get_by_id = AsyncMock(return_value=category)

    result = await service.get_by_id(1)

    category_repo.get_by_id.assert_awaited_once_with(1)
    assert result is category


@pytest.mark.asyncio
async def test_get_by_name(service, category_repo):
    category = TransactionCategory(id=1, name="Food", type="expense")
    category_repo.get_by_name = AsyncMock(return_value=category)

    result = await service.get_by_name("Food")

    category_repo.get_by_name.assert_awaited_once_with("Food")
    assert result is category


@pytest.mark.asyncio
async def test_get_by_type(service, category_repo):
    categories = [
        TransactionCategory(id=1, name="Food", type="expense"),
    ]

    category_repo.get_by_type = AsyncMock(return_value=categories)

    result = await service.get_by_type(TransactionType.EXPENSE)

    category_repo.get_by_type.assert_awaited_once_with("expense")
    assert result == categories


@pytest.mark.asyncio
async def test_create_category_success(service, category_repo):
    data = CategoryCreate(
        name="Food",
        type=TransactionType.EXPENSE,
    )

    category = TransactionCategory(id=1, name="Food", type="expense")

    category_repo.get_by_name = AsyncMock(return_value=None)
    category_repo.create = AsyncMock(return_value=category)

    result = await service.create(data)

    category_repo.get_by_name.assert_awaited_once_with("Food")
    category_repo.create.assert_awaited_once_with(data)

    assert result is category


@pytest.mark.asyncio
async def test_create_category_already_exists(service, category_repo):
    data = CategoryCreate(
        name="Food",
        type=TransactionType.EXPENSE,
    )

    category_repo.get_by_name = AsyncMock(
        return_value=TransactionCategory(id=1, name="Food", type="expense")
    )

    with pytest.raises(AlreadyExists):
        await service.create(data)

    category_repo.get_by_name.assert_awaited_once_with("Food")
    category_repo.create.assert_not_called()


@pytest.mark.asyncio
async def test_delete_category(service, category_repo):
    category = TransactionCategory(id=1, name="Food", type="expense")

    category_repo.delete = AsyncMock(return_value=None)

    await service.delete(category)

    category_repo.delete.assert_awaited_once_with(category)
