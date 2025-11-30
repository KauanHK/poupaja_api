from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import joinedload
from typing import List

from app.models.transactions import Transaction
from app.models.categories import TransactionCategory
from app.schemas.transactions import TransactionCreate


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


async def get_transactions_for_user(
    db: AsyncSession, 
    user_id: int
) -> List[Transaction]:
    """
    Obtém todas as transações de um usuário específico.
    
    Args:
        db (AsyncSession): Sessão do banco de dados.
        user_id (int): ID do usuário cujas transações serão obtidas.
    """

    stmt = (
        select(Transaction)
        .options(joinedload(Transaction.category))
        .where(Transaction.user_id == user_id)
        .order_by(Transaction.transaction_date.desc())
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
