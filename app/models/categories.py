from pydantic import ConfigDict
from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship

from app.db.base import Base


class TransactionCategory(Base):
    """Model para categorias de transações financeiras."""

    __tablename__ = "transaction_categories"

    id = Column(Integer, primary_key=True, index=True)
    descricao = Column(String(100), nullable=False, unique=True)
    cor_hexa = Column(String(7))

    transactions = relationship("Transaction", back_populates="category")

    model_config = ConfigDict(from_attributes=True)
