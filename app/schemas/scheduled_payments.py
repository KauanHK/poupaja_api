from pydantic import BaseModel, ConfigDict
from datetime import datetime
from decimal import Decimal

from app.core.types.common import (
    Id,
    DatetimeUTC,
    MoneyAmount,
    Description,
)


class ScheduledPaymentCreate(BaseModel):
    """Representa os dados necessários para criar um pagamento agendado."""

    amount: MoneyAmount
    description: Description
    due_date: DatetimeUTC


class BotScheduledPaymentCreate(ScheduledPaymentCreate):
    """Pagamento agendado criado via bot."""
    user_id: Id


class ScheduledPaymentRead(BaseModel):
    """Representa os dados de um pagamento agendado."""
    
    id: Id
    user_id: Id
    amount: MoneyAmount
    description: Description
    due_date: DatetimeUTC
    created_at: DatetimeUTC

    model_config = ConfigDict(from_attributes=True)
