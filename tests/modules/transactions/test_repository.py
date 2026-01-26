"""
Testes para o repositório de transações.
"""

import pytest

from app.core.exceptions import NotFound
from app.modules.transactions.repository import TransactionRepository
from app.modules.transactions.schemas import QueryTransactions


@pytest.mark.asyncio
async def test_get_by_id_success(db_session, transaction_factory):
    transaction = await transaction_factory()
    db_session.add(transaction)
    await db_session.commit()
    await db_session.refresh(transaction)

    repo = TransactionRepository(db_session)

    result = await repo.get_by_id(transaction.id)

    assert result.id == transaction.id
    assert result.amount == transaction.amount


@pytest.mark.asyncio
async def test_get_by_id_not_found(db_session):
    repo = TransactionRepository(db_session)

    with pytest.raises(NotFound):
        await repo.get_by_id(9999)


@pytest.mark.asyncio
async def test_fetch_page_returns_paginated_transactions(
    db_session, transaction_factory, user_factory
):
    user = await user_factory()
    db_session.add(user)
    await db_session.commit()

    transactions = [await transaction_factory(user_id=user.id) for _ in range(5)]
    db_session.add_all(transactions)
    await db_session.commit()

    repo = TransactionRepository(db_session)

    filters = QueryTransactions(user_id=user.id)
    result = await repo.fetch_page(page=1, page_size=2, filters=filters)

    assert len(result) == 2


@pytest.mark.asyncio
async def test_fetch_page_with_filters(db_session, transaction_factory, user_factory):
    user = await user_factory()
    db_session.add(user)
    await db_session.commit()

    income = await transaction_factory(user_id=user.id, type="income")
    expense = await transaction_factory(user_id=user.id, type="expense")

    db_session.add_all([income, expense])
    await db_session.commit()

    repo = TransactionRepository(db_session)

    filters = QueryTransactions(user_id=user.id, transaction_type="expense")
    result = await repo.fetch_page(page=1, page_size=10, filters=filters)

    assert len(result) == 1
    assert result[0].type == "expense"


@pytest.mark.asyncio
async def test_count_transactions(db_session, transaction_factory, user_factory):
    user = await user_factory()
    db_session.add(user)
    await db_session.commit()

    transactions = [await transaction_factory(user_id=user.id) for _ in range(3)]
    db_session.add_all(transactions)
    await db_session.commit()

    repo = TransactionRepository(db_session)

    filters = QueryTransactions(user_id=user.id)
    count = await repo.count(filters=filters)

    assert count == 3


@pytest.mark.asyncio
async def test_count_with_type_filter(db_session, transaction_factory, user_factory):
    user = await user_factory()
    db_session.add(user)
    await db_session.commit()

    db_session.add_all(
        [
            await transaction_factory(user_id=user.id, type="income"),
            await transaction_factory(user_id=user.id, type="expense"),
            await transaction_factory(user_id=user.id, type="expense"),
        ]
    )
    await db_session.commit()

    repo = TransactionRepository(db_session)

    filters = QueryTransactions(user_id=user.id, transaction_type="expense")
    count = await repo.count(filters=filters)

    assert count == 2


@pytest.mark.asyncio
async def test_create_transaction(
    db_session, transaction_factory, user_factory, category_factory
):
    user = await user_factory()
    category = await category_factory()
    db_session.add_all([user, category])
    await db_session.commit()

    from app.modules.transactions.schemas import TransactionCreate

    transaction_create = TransactionCreate(
        user_id=user.id,
        category_id=category.id,
        amount=100.0,
        type="expense",
        description="Test transaction",
        transaction_date="2026-01-26",
    )

    repo = TransactionRepository(db_session)
    created = await repo.create(transaction_create)

    assert created.id is not None
    assert created.amount == 100.0
    assert created.user_id == user.id


@pytest.mark.asyncio
async def test_update_transaction(db_session, transaction_factory):
    transaction = await transaction_factory(amount=50.0)
    db_session.add(transaction)
    await db_session.commit()
    await db_session.refresh(transaction)

    transaction.amount = 100.0

    repo = TransactionRepository(db_session)
    await repo.update(transaction)

    refreshed = await repo.get_by_id(transaction.id)
    assert refreshed.amount == 100.0


@pytest.mark.asyncio
async def test_delete_transaction(db_session, transaction_factory):
    transaction = await transaction_factory()
    db_session.add(transaction)
    await db_session.commit()
    await db_session.refresh(transaction)

    repo = TransactionRepository(db_session)
    await repo.delete(transaction)

    with pytest.raises(NotFound):
        await repo.get_by_id(transaction.id)
