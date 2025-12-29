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

    user_id: Id | None = None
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


class QueryScheduledPayments(BaseModel):
    """Queries para consulta de transações."""
    
    user_id: Id | None = None
    start_date: DatetimeUTC | None = None
    end_date: DatetimeUTC | None = None
    min_amount: MoneyAmount | None = None
    max_amount: MoneyAmount | None = None
    description_contains: Description | None = None
