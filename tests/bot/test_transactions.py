from fastapi import status
from httpx import AsyncClient, Response
from datetime import datetime
from decimal import Decimal

from app.core.config import settings
from app.models.transaction_type import TransactionType

import pytest
from tests.api_clients.bot.transactions_bot import TransactionsBot
from tests.utils import (
    UserData,
    TransactionData,
)


@pytest.mark.asyncio
async def test_create_transaction(
    transactions_bot: TransactionsBot,
    user: UserData,
):
    """Testa a criação de uma transação via bot."""
    
    transaction_data = TransactionData(
        user_id=user['id'],
        type=TransactionType.INCOME.value,
        amount='100.50',
        description='Salário',
        transaction_date=datetime.now().isoformat(),
    )

    response = await transactions_bot.create(
        payload=transaction_data,
    )

    assert response.status_code == status.HTTP_201_CREATED, response.text
    data = response.json()
    assert data['amount'] == transaction_data['amount']
    assert data['type'] == transaction_data['type']
    assert data['description'] == transaction_data['description']
    assert data['user_id'] == transaction_data['user_id']


@pytest.mark.asyncio
async def test_create_expense_transaction(
    transactions_bot: TransactionsBot,
    user: UserData,
):
    """Testa a criação de uma transação de despesa via bot."""

    payload = TransactionData(
        user_id=user['id'],
        type=TransactionType.EXPENSE.value,
        amount='50.00',
        description='Supermercado',
        transaction_date=datetime.now().isoformat(),
    )

    response = await transactions_bot.create(payload=payload)

    assert response.status_code == status.HTTP_201_CREATED, response.text

    data = response.json()
    assert data['type'] == TransactionType.EXPENSE.value
    assert data['amount'] == payload['amount']


@pytest.mark.asyncio
async def test_create_transaction_without_bot_secret(
    transactions_bot: TransactionsBot,
    user: UserData,
):
    """Testa a criação de transação sem o header de segurança."""

    payload = TransactionData(
        user_id=user['id'],
        type=TransactionType.INCOME.value,
        amount='100.50',
        description='Salário',
        transaction_date=datetime.now().isoformat(),
    )

    response = await transactions_bot.create(
        headers=None,
        payload=payload,
    )

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT, response.text


@pytest.mark.asyncio
async def test_list_transactions(
    transactions_bot: TransactionsBot,
    user: UserData,
):
    """Testa a listagem de transações via bot."""

    # Cria algumas transações
    for i in range(3):
        transaction_data = TransactionData(
            user_id=user['id'],
            type=TransactionType.INCOME.value if i % 2 == 0 else TransactionType.EXPENSE.value,
            amount=str(Decimal('100.00') + Decimal(i)),
            description=f'Transação {i}',
            transaction_date=datetime.now().isoformat(),
        )

        response = await transactions_bot.create(
            payload=transaction_data
        )

        assert response.status_code == status.HTTP_201_CREATED

    # Lista as transações
    response = await transactions_bot.list(
        params={
            'user_id': user['id'],
        }
    )

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert len(data) >= 3


@pytest.mark.asyncio
async def test_list_transactions_with_filters(
    transactions_bot: TransactionsBot,
    user: UserData,
):
    """Testa a listagem de transações com filtros."""

    # Cria transações de renda
    for i in range(2):
        transaction_data = TransactionData(
            user_id=user['id'],
            type=TransactionType.INCOME.value,
            amount=str(Decimal('100.00') + Decimal(i)),
            description=f'Salário {i}',
            transaction_date=datetime.now().isoformat(),
        )

        response = await transactions_bot.create(
            payload=transaction_data,
        )

        assert response.status_code == status.HTTP_201_CREATED

    # Cria transações de despesa
    for i in range(2):
        transaction_data = TransactionData(
            user_id=user['id'],
            type=TransactionType.EXPENSE.value,
            amount=str(Decimal('50.00') + Decimal(i)),
            description=f'Despesa {i}',
            transaction_date=datetime.now().isoformat(),
        )

        response = await transactions_bot.create(
            payload=transaction_data,
        )

        assert response.status_code == status.HTTP_201_CREATED

    # Lista apenas transações de renda
    response = await transactions_bot.list(
        params={
            'user_id': user['id'],
            'transaction_type': TransactionType.INCOME.value,
        }
    )

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert len(data) == 2
    for transaction in data:
        assert transaction['type'] == TransactionType.INCOME.value


@pytest.mark.asyncio
async def test_list_transactions_without_bot_secret(client: AsyncClient):
    """Testa a listagem de transações sem o header de segurança."""

    response = await client.get(
        'bot/transactions/',
        params={
            'user_id': 1,
        }
    )

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT, response.text


@pytest.mark.asyncio
async def test_delete_transaction(
    transactions_bot: TransactionsBot,
    user: UserData,
):
    """Testa a deleção de uma transação via bot."""

    # Cria uma transação
    transaction_data = TransactionData(
        user_id=user['id'],
        type=TransactionType.INCOME.value,
        amount='100.50',
        description='Salário',
        transaction_date=datetime.now().isoformat(),
    )
    response = await transactions_bot.create(
        payload=transaction_data,
    )

    assert response.status_code == status.HTTP_201_CREATED
    tx_id = response.json()['id']

    # Deleta a transação
    response = await transactions_bot.delete(
        transaction_id=tx_id,
        user_id=user['id'],
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.json()['detail'] == "Transaction deleted successfully"


@pytest.mark.asyncio
async def test_delete_transaction_not_found(
    transactions_bot: TransactionsBot,
    user: UserData,
):
    """Testa a deleção de uma transação inexistente."""

    response = await transactions_bot.delete(
        transaction_id=9999,
        user_id=user['id'],
    )

    assert response.status_code == status.HTTP_404_NOT_FOUND


@pytest.mark.asyncio
async def test_delete_transaction_without_bot_secret(
    transactions_bot: TransactionsBot,
    user: UserData,
):
    """Testa a deleção de transação sem o header de segurança."""

    response = await transactions_bot.delete(
        transaction_id=1,
        user_id=1,
        headers=None,
    )

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT, response.text
