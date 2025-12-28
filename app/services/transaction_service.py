from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, Select
from sqlalchemy.orm import joinedload

from app.models.user import User
from app.models.transactions import Transaction
from app.schemas.transactions import TransactionCreate, QueryTransactions
from app.core.exceptions import NotFound


async def create_transaction(
    db: AsyncSession, 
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
        user_id=tx_in.user_id,
        type=tx_in.type,
        amount=tx_in.amount,
        description=tx_in.description,
        transaction_date=tx_in.transaction_date,
        category_id=tx_in.category_id,
    )

    db.add(tx)
    await db.commit()
    await db.refresh(tx)
    return await get_user_transaction(db, tx.user_id, tx.id)


async def get_transactions(
    db: AsyncSession, 
    filters: QueryTransactions,
) -> list[Transaction]:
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
    tx_id: int
) -> Transaction | None:
    """
    Obtém uma transação específica.

    Args:
        db (AsyncSession): Sessão do banco de dados.
        tx_id (int): ID da transação a ser obtida.
    """

    stmt = (
        select(Transaction)
        .options(joinedload(Transaction.category))
        .where(Transaction.id == tx_id)
    )
    res = await db.execute(stmt)
    transaction = res.scalars().first()
    if transaction is None:
        raise NotFound('Transaction not found')
    return transaction


async def get_user_transaction(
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
    transaction = res.scalars().first()
    if transaction is None:
        raise NotFound('Transaction not found')
    return transaction


async def get_and_delete_transaction(
    db: AsyncSession, 
    user: User, 
    tx_id: int
) -> None:
    """
    Deleta uma transação específica de um usuário.

    Args:
        db (AsyncSession): Sessão do banco de dados.
        user_id (int): ID do usuário dono da transação.
        tx_id (int): ID da transação a ser deletada.
    """

    tx = await get_user_transaction(db, user, tx_id)
    await db.delete(tx)
    await db.commit()


async def delete_transaction(
    db: AsyncSession,
    transaction: Transaction,
) -> None:
    """
    Deleta uma transação específica.

    Args:
        db (AsyncSession): Sessão do banco de dados.
        transaction (Transaction): Transação a ser deletada.
    """

    await db.delete(transaction)
    await db.commit()


def _filter_transactions_statement(
    base_stmt: Select,
    filters: QueryTransactions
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
