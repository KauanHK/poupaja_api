from datetime import datetime
from decimal import Decimal
from enum import Enum
from typing import Optional, TYPE_CHECKING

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
from app.categories.model import TransactionCategory

if TYPE_CHECKING:
    from app.users.model import User


class TransactionType(str, Enum):
    INCOME = "income"
    EXPENSE = "expense"


class Transaction(Base):
    """Model para transações financeiras."""

    __tablename__ = "transactions"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, index=True)

    user_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    category_id: Mapped[Optional[int]] = mapped_column(
        BigInteger,
        ForeignKey("transaction_categories.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    type: Mapped[TransactionType] = mapped_column(
        Enum(TransactionType, name="transaction_type", create_type=False),
        nullable=False,
    )

    amount: Mapped[Decimal] = mapped_column(Numeric(18, 2), nullable=False)

    description: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    transaction_date: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, index=True
    )

    created_at: Mapped[datetime] = mapped_column(server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        server_default=func.now(), onupdate=func.now()
    )

    user: Mapped[User] = relationship("User", back_populates="transactions")

    category: Mapped[TransactionCategory] = relationship(
        "TransactionCategory",
        lazy="selectin",
        back_populates="transactions",
    )
