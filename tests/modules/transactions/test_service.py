"""
Testes do serviço de transações.
"""

from datetime import datetime, timezone, timedelta

import pytest
from unittest.mock import AsyncMock

from app.modules.transactions.service import TransactionService
from app.modules.transactions.model import Transaction
from app.modules.transactions.schemas import (
    TransactionRead,
    TransactionUpdate,
    TransactionCreate,
    PaginatedTransactions,
    QueryTransactions,
)
from app.modules.users.model import User


@pytest.fixture
def transaction():
    now = datetime.now(timezone.utc)
    return Transaction(
        id=1,
        user_id=1,
        category_id=1,
        amount=100.0,
        type="expense",
        description="Test transaction",
        transaction_date=now.date(),
        created_at=now,
        updated_at=now,
    )


@pytest.fixture
def user():
    now = datetime.now(timezone.utc)
    return User(
        id=1,
        name="testuser",
        phone="11999999999",
        email="test@example.com",
        doc_type="cpf",
        doc_number="12345678900",
        password_hash="hashedpassword",
        expiration=now + timedelta(days=30),
        created_at=now,
        updated_at=now,
        is_active=True,
        is_admin=False,
        is_verified=True,
        is_premium=False,
    )


@pytest.fixture
def transaction_repo_mock():
    repo = AsyncMock()
    return repo


@pytest.fixture
def service(uow, transaction_repo_mock):
    return TransactionService(uow=uow, transaction_repo=transaction_repo_mock)


@pytest.mark.asyncio
async def test_paginate_returns_paginated_transactions(
    service, transaction_repo_mock, transaction
):
    transaction_repo_mock.count.return_value = 1
    transaction_repo_mock.fetch_page.return_value = [transaction]

    filters = QueryTransactions(user_id=1)

    result = await service.paginate(filters=filters, page=1, page_size=10)

    assert isinstance(result, PaginatedTransactions)
    assert result.total == 1
    assert len(result.items) == 1
    assert isinstance(result.items[0], TransactionRead)

    transaction_repo_mock.count.assert_awaited_once()
    transaction_repo_mock.fetch_page.assert_awaited_once()


@pytest.mark.asyncio
async def test_get_by_id_success(service, transaction_repo_mock, transaction, user):
    pytest.skip()
    transaction_repo_mock.get_by_id.return_value = transaction

    result = await service.get_user_transaction(1, user.id)

    assert isinstance(result, Transaction)
    assert result.id == transaction.id

    transaction_repo_mock.get_by_id.assert_awaited_once_with(1)


@pytest.mark.asyncio
async def test_create_transaction(service, transaction_repo_mock, transaction):
    transaction_repo_mock.create.return_value = transaction

    transaction_create = TransactionCreate(
        user_id=1,
        category_id=1,
        amount=100.0,
        type="expense",
        description="Test transaction",
        transaction_date="2026-01-26",
    )

    result = await service.create(transaction_create)

    assert isinstance(result, Transaction)
    assert result.amount == 100.0

    transaction_repo_mock.create.assert_awaited_once_with(transaction_create)


@pytest.mark.asyncio
async def test_update_transaction(service, transaction_repo_mock, transaction, user):
    transaction_repo_mock.get_by_id.return_value = transaction

    update_data = TransactionUpdate(amount=200.0, description="Updated")

    result = await service.update(1, update_data, user)

    assert isinstance(result, Transaction)
    assert result.amount == 200.0
    assert result.description == "Updated"

    transaction_repo_mock.get_by_id.assert_awaited_once_with(1)
    transaction_repo_mock.update.assert_awaited_once_with(transaction=transaction)


@pytest.mark.asyncio
async def test_delete_transaction(service, transaction_repo_mock, transaction, user):
    pytest.skip()
    transaction_repo_mock.get_by_id.return_value = transaction

    await service.delete(1, user)

    transaction_repo_mock.get_by_id.assert_awaited_once_with(1)
    transaction_repo_mock.delete.assert_awaited_once_with(transaction)
