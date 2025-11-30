from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, Field
from pydantic import ConfigDict

from app.schemas.categories import CategoryRead

class TransactionCreate(BaseModel):
    """Representa os dados necessários para criar uma transação financeira."""

    type: str = Field(..., pattern="^(income|expense)$")
    amount: Decimal
    description: str | None = None
    category_id: int | None = None
    transaction_date: datetime


class TransactionRead(BaseModel):
    """Representa os dados de uma transação financeira."""
    
    id: int
    user_id: int
    type: str
    amount: Decimal
    description: str | None
    transaction_date: datetime
    created_at: datetime | None
    category: CategoryRead

    model_config = ConfigDict(from_attributes=True)
