from pydantic import BaseModel

from app.schemas.categories import CategoryRead
from app.core.types.common import (
    Id, Description, DatetimeUTC, MoneyAmount, CreatedAt
)
from app.core.types.transaction import TransactionType


class TransactionCreate(BaseModel):
    """Representa os dados necessários para criar uma transação financeira."""

    type: TransactionType
    amount: MoneyAmount
    description: Description | None = None
    category_id: Id | None = None
    transaction_date: DatetimeUTC


class TransactionRead(BaseModel):
    """Representa os dados de uma transação financeira."""
    
    id: Id
    user_id: Id
    type: TransactionType
    amount: MoneyAmount
    description: Description | None
    transaction_date: DatetimeUTC
    created_at: CreatedAt | None
    category: CategoryRead
