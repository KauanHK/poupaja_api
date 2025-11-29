from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, Field
from pydantic import ConfigDict


class TransactionCreate(BaseModel):
    type: str = Field(..., pattern="^(income|expense)$")
    amount: Decimal
    description: str | None = None
    transaction_date: datetime


class TransactionRead(BaseModel):
    id: int
    user_id: int
    type: str
    amount: Decimal
    description: str | None
    transaction_date: datetime
    created_at: datetime | None

    model_config = ConfigDict(from_attributes=True)
