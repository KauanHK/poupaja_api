"""Schemas Pydantic para lembretes de pagamento."""

from typing import Self

from pydantic import BaseModel, ConfigDict, model_validator, computed_field

from app.core.types.common import (
    Id,
    DatetimeUTC,
)

from app.schemas.common import ResponsePaginated, QueryPaginated


class PaymentReminderBase(BaseModel):
    """Campos comuns para criar e ler lembretes."""

    payment_id: Id
    error_message: str | None = None
    sent_at: DatetimeUTC

    @computed_field
    @property
    def success(self) -> bool:
        """Indica se o lembrete foi enviado com sucesso."""
        return self.error_message is None


PaymentReminderCreate = PaymentReminderBase


class PaymentReminderRead(PaymentReminderBase):
    """Formato de resposta da API com todos os campos."""

    id: Id

    model_config = ConfigDict(from_attributes=True)


class QueryPaymentReminders(QueryPaginated):
    """Filtros para consulta de lembretes de pagamento."""

    payment_id: Id | None = None
    success: bool | None = None


PaginatedPaymentReminders = ResponsePaginated[PaymentReminderRead]
