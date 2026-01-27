from pydantic import BaseModel, ConfigDict

from app.common.schemas import ResponsePaginated, QueryPaginated
from app.common.types.common import (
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


class ScheduledPaymentRead(BaseModel):
    """Representa os dados de um pagamento agendado."""

    id: Id
    user_id: Id
    amount: MoneyAmount
    description: Description
    due_date: DatetimeUTC
    created_at: DatetimeUTC

    model_config = ConfigDict(from_attributes=True)


class QueryScheduledPayments(QueryPaginated):
    """Filtros e paginação para pagamentos agendados."""

    user_id: Id | None = None
    start_date: DatetimeUTC | None = None
    end_date: DatetimeUTC | None = None
    min_amount: MoneyAmount | None = None
    max_amount: MoneyAmount | None = None
    description_contains: Description | None = None


ScheduledPaymentsPaginated = ResponsePaginated[ScheduledPaymentRead]
