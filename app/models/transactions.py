import enum
from datetime import datetime
from decimal import Decimal
from typing import Optional

from sqlalchemy import (
    String,
    Numeric,
    DateTime,
    ForeignKey,
    Enum,
    func,
    BigInteger,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.user import User
from app.models.categories import TransactionCategory


class TransactionType(str, enum.Enum):
    INCOME = 'income'
    EXPENSE = 'expense'


class Transaction(Base):
    """Model para transações financeiras."""

    __tablename__ = 'transactions'

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, index=True)
    
    user_id: Mapped[int] = mapped_column(
        BigInteger, 
        ForeignKey('users.id', ondelete='CASCADE'), 
        nullable=False,
        index=True
    )

    category_id: Mapped[Optional[int]] = mapped_column(
        BigInteger,
        ForeignKey('transaction_categories.id', ondelete='SET NULL'), 
        nullable=True,
        index=True
    )

    type: Mapped[TransactionType] = mapped_column(
        Enum(TransactionType, name='transaction_type', create_type=False), 
        nullable=False
    )

    amount: Mapped[Decimal] = mapped_column(Numeric(18, 2), nullable=False)

    description: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    transaction_date: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), 
        nullable=False, 
        index=True
    )

    created_at: Mapped[datetime] = mapped_column(server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        server_default=func.now(), 
        onupdate=func.now()
    )

    user: Mapped[User] = relationship('User', back_populates='transactions')
    
    category: Mapped[Optional[TransactionCategory]] = relationship(
        'TransactionCategory', 
        back_populates='transactions'
    )

    def __repr__(self) -> str:
        return f"<Transaction(id={self.id}, amount={self.amount}, type='{self.type}', date='{self.transaction_date}')>"
