from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List

from app.models.transactions import Transaction
from app.schemas.transactions import TransactionCreate


async def create_transaction(db: AsyncSession, user_id: int, tx_in: TransactionCreate) -> Transaction:
    tx = Transaction(
        user_id=user_id,
        type=tx_in.type,
        amount=tx_in.amount,
        description=tx_in.description,
        transaction_date=tx_in.transaction_date,
    )
    db.add(tx)
    await db.commit()
    await db.refresh(tx)
    return tx


async def get_transactions_for_user(db: AsyncSession, user_id: int) -> List[Transaction]:
    stmt = select(Transaction).where(Transaction.user_id == user_id).order_by(Transaction.transaction_date.desc())
    res = await db.execute(stmt)
    return res.scalars().all()


async def get_transaction(db: AsyncSession, user_id: int, tx_id: int) -> Transaction | None:
    stmt = select(Transaction).where(Transaction.user_id == user_id, Transaction.id == tx_id)
    res = await db.execute(stmt)
    return res.scalars().first()


async def delete_transaction(db: AsyncSession, user_id: int, tx_id: int) -> bool:
    tx = await get_transaction(db, user_id, tx_id)
    if not tx:
        return False
    await db.delete(tx)
    await db.commit()
    return True
