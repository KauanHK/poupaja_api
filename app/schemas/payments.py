"""Schemas Pydantic para pagamentos de assinatura."""

from pydantic import BaseModel, ConfigDict, Field

from app.core.types.common import (
    Id,
    DatetimeUTC,
    MoneyAmount,
    CreatedAt,
    UpdatedAt,
)
from app.schemas.common import ResponsePaginated, QueryPaginated


class PaymentBase(BaseModel):
    """Campos comuns para criar e ler pagamentos."""

    amount: MoneyAmount
    status: str = Field(description="Status do pagamento")


class PaymentCreate(PaymentBase):
    """Dados para criar um pagamento."""

    user_id: Id
    pix_qr_code: str
    expires_at: DatetimeUTC


class PaymentUpdate(BaseModel):
    """Dados para atualização parcial de pagamento."""

    status: str | None = None
    paid_at: DatetimeUTC | None = None
    refunded_at: DatetimeUTC | None = None
    reminded_at: DatetimeUTC | None = None


class PaymentRead(PaymentBase):
    """Formato de resposta da API com todos os campos."""

    id: Id
    user_id: Id
    pix_qr_code: str
    expires_at: DatetimeUTC
    paid_at: DatetimeUTC | None = None
    refunded_at: DatetimeUTC | None = None
    reminded_at: DatetimeUTC | None = None
    created_at: CreatedAt
    updated_at: UpdatedAt | None = None

    model_config = ConfigDict(from_attributes=True)


class QueryPayments(QueryPaginated):
    """Filtros para consulta de pagamentos."""

    user_id: Id | None = None
    status: str | None = None
    reminded: bool | None = None


PaginatedPayments = ResponsePaginated[PaymentRead]
