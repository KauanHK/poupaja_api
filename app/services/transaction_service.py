from sqlalchemy.orm import Session
from typing import List

from app.models.transactions import Transaction
from app.schemas.transactions import TransactionCreate


def create_transaction(db: Session, user_id: int, tx_in: TransactionCreate) -> Transaction:
    tx = Transaction(
        user_id=user_id,
        type=tx_in.type,
        amount=tx_in.amount,
        description=tx_in.description,
        transaction_date=tx_in.transaction_date,
    )
    db.add(tx)
    db.commit()
    db.refresh(tx)
    return tx


def get_transactions_for_user(db: Session, user_id: int) -> List[Transaction]:
    return db.query(Transaction).filter(Transaction.user_id == user_id).order_by(Transaction.transaction_date.desc()).all()


def get_transaction(db: Session, user_id: int, tx_id: int) -> Transaction | None:
    return db.query(Transaction).filter(Transaction.user_id == user_id, Transaction.id == tx_id).first()


def delete_transaction(db: Session, user_id: int, tx_id: int) -> bool:
    tx = get_transaction(db, user_id, tx_id)
    if not tx:
        return False
    db.delete(tx)
    db.commit()
    return True
