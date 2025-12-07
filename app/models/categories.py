from sqlalchemy import (
    String, BigInteger, UniqueConstraint
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.transaction_type import TransactionType
from sqlalchemy import Enum

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.models.transactions import Transaction 


class TransactionCategory(Base):
    """Model para categorias de transações financeiras."""

    __tablename__ = 'transaction_categories'

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, index=True)
    
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    color: Mapped[str | None] = mapped_column(String(9), nullable=True)
    
    type: Mapped[TransactionType] = mapped_column(
        Enum(TransactionType, name='transaction_type', create_type=False),
        nullable=False,
        default=TransactionType.EXPENSE
    )

    transactions: Mapped[list[Transaction]] = relationship(
        'Transaction', 
        back_populates='category'
    )

    __table_args__ = (
        UniqueConstraint('name', 'type', name='uq_category_name_type'),
    )

    def __repr__(self) -> str:
        return f"<Category(id={self.id}, name='{self.name}', type='{self.type}')>"
