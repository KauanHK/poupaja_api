from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, Field
from pydantic import ConfigDict


class ScheduledPaymentCreate(BaseModel):
    amount: Decimal
    description: str | None = None
    due_date: datetime


class ScheduledPaymentRead(BaseModel):
    id: int
    user_id: int
    amount: Decimal
    description: str | None
    due_date: datetime
    created_at: datetime | None

    model_config = ConfigDict(from_attributes=True)
