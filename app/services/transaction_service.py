from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, Select
from sqlalchemy.orm import joinedload
from datetime import datetime
from dataclasses import dataclass
from typing import List

from app.models.transactions import Transaction
from app.schemas.transactions import TransactionCreate


@dataclass(frozen=True)
class Filters:
    user_id: int
    start_date: datetime | None = None
    end_date: datetime | None = None
    min_amount: float | None = None
    max_amount: float | None = None
    description_contains: str | None = None
    transaction_type: str | None = None
    category_id: int | None = None


async def create_transaction(
    db: AsyncSession, 
    user_id: int, 
    tx_in: TransactionCreate
) -> Transaction:
    """
    Cria uma transação no banco de dados.

    Args:
        db (AsyncSession): Sessão do banco de dados.
        user_id (int): ID do usuário que está criando a transação.
        tx_in (TransactionCreate): Dados da transação a ser criada.
    """
    tx = Transaction(
        user_id=user_id,
        type=tx_in.type,
        amount=tx_in.amount,
        description=tx_in.description,
        transaction_date=tx_in.transaction_date,
        category_id=tx_in.category_id,
    )

    db.add(tx)
    await db.commit()
    await db.refresh(tx)
    return await get_transaction(db, user_id, tx.id)


async def get_transactions(
    db: AsyncSession, 
    user_id: int,
    filters: Filters
) -> List[Transaction]:
    """
    Obtém todas as transações de um usuário específico.
    
    Args:
        db (AsyncSession): Sessão do banco de dados.
        user_id (int): ID do usuário cujas transações serão obtidas.
    """

    base_stmt = (
        select(Transaction)
        .options(joinedload(Transaction.category))
        .order_by(Transaction.transaction_date.desc())
    )
    stmt = _filter_transactions_statement(
        base_stmt=base_stmt,
        filters=filters
    )

    res = await db.execute(stmt)
    return res.scalars().all()


async def get_transaction(
    db: AsyncSession, 
    user_id: int, 
    tx_id: int
) -> Transaction | None:
    """
    Obtém uma transação específica de um usuário.

    Args:
        db (AsyncSession): Sessão do banco de dados.
        user_id (int): ID do usuário dono da transação.
        tx_id (int): ID da transação a ser obtida.
    """

    stmt = (
        select(Transaction)
        .options(joinedload(Transaction.category))
        .where(Transaction.user_id == user_id, Transaction.id == tx_id)
    )
    res = await db.execute(stmt)
    return res.scalars().first()


async def delete_transaction(
    db: AsyncSession, 
    user_id: int, 
    tx_id: int
) -> bool:
    """
    Deleta uma transação específica de um usuário.

    Args:
        db (AsyncSession): Sessão do banco de dados.
        user_id (int): ID do usuário dono da transação.
        tx_id (int): ID da transação a ser deletada.
    """

    tx = await get_transaction(db, user_id, tx_id)
    if not tx:
        return False
    await db.delete(tx)
    await db.commit()
    return True


def _filter_transactions_statement(
    base_stmt: Select,
    filters: Filters
):
    """
    Aplica filtros a uma declaração de seleção de transações.

    Args:
        base_stmt (Select): Declaração de seleção inicial.
        filter (Filter): Filtros a serem aplicados.
    """

    conditions = []
    if filters.user_id is not None:
        conditions.append(Transaction.user_id == filters.user_id)

    if filters.start_date is not None:
        conditions.append(Transaction.transaction_date >= filters.start_date)

    if filters.end_date is not None:
        conditions.append(Transaction.transaction_date <= filters.end_date)

    if filters.min_amount is not None:
        conditions.append(Transaction.amount >= filters.min_amount)

    if filters.max_amount is not None:
        conditions.append(Transaction.amount <= filters.max_amount)

    if filters.description_contains is not None:
        conditions.append(Transaction.description.ilike(f"%{filters.description_contains}%"))

    if filters.transaction_type is not None:
        conditions.append(Transaction.type == filters.transaction_type)

    if filters.category_id is not None:
        conditions.append(Transaction.category_id == filters.category_id)

    if not conditions:
        return base_stmt
    return base_stmt.where(*conditions)
