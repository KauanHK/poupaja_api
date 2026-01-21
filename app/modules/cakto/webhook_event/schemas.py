"""Schemas Pydantic para WebhookEvent e payloads da Cakto."""

from decimal import Decimal
from pydantic import BaseModel, ConfigDict, EmailStr
from typing import Literal

from app.core.types.common import DatetimeUTC


class WebhookEventRead(BaseModel):
    """Schema de leitura de evento de webhook."""

    id: int
    provider: str
    event_type: str
    external_order_id: str
    idempotency_key: str
    processed: bool
    error_count: int
    last_error: str | None = None
    received_at: DatetimeUTC
    processed_at: DatetimeUTC | None = None

    model_config = ConfigDict(from_attributes=True)


class WebhookResponse(BaseModel):
    """Resposta do webhook."""

    success: bool
    message: str
    event_id: int
    order_id: str


class CaktoCustomerData(BaseModel):
    """Dados do cliente no webhook."""

    name: str
    email: EmailStr
    birthDate: DatetimeUTC | None = None
    phone: str
    docType: str
    docNumber: str

    model_config = ConfigDict(from_attributes=True)


class CaktoProductData(BaseModel):
    """Dados do produto no webhook."""

    id: str
    name: str
    short_id: str
    supportEmail: str
    type: str | None = None
    invoiceDescription: str | None = None

    model_config = ConfigDict(from_attributes=True)


class CaktoOfferData(BaseModel):

    id: str
    image: str | None = None
    name: str
    price: Decimal

    model_config = ConfigDict(from_attributes=True)


class CaktoCommissionData(BaseModel):
    """Dados de comissão no webhook."""

    user: str
    totalAmount: Decimal
    percentage: Decimal
    type: str

    model_config = ConfigDict(from_attributes=True)


class CaktoPixData(BaseModel):
    """Dados do PIX no webhook."""

    qrCode: str | None = None
    user_journey: str | None = None
    expirationDate: DatetimeUTC | None = None

    model_config = ConfigDict(from_attributes=True)


class CaktoWebhookData(BaseModel):
    """Dados principais do webhook da Cakto."""

    id: str
    refId: str
    customer: CaktoCustomerData
    address: dict | None = None
    shipping: dict | None = None
    affiliate: str
    offer: CaktoOfferData
    offer_type: str
    product: CaktoProductData
    checkout: int
    parent_order: str
    subscription: str | None = None
    subscription_period: str | None = None
    checkoutUrl: str
    status: str
    baseAmount: Decimal
    discount: str | None = None
    amount: Decimal
    commissions: list[CaktoCommissionData]
    fees: Decimal
    couponCode: str | None = None
    reason: str | None = None
    refund_reason: str | None = None
    paymentMethod: str
    paymentMethodName: str
    installments: int
    utm_source: str | None = None
    utm_medium: str | None = None
    utm_campaign: str | None = None
    utm_term: str | None = None
    utm_content: str | None = None
    sck: str | None = None
    fbc: str | None = None
    fbp: str | None = None
    createdAt: DatetimeUTC
    due_date: DatetimeUTC | None = None
    paidAt: DatetimeUTC | None = None
    refundedAt: DatetimeUTC | None = None
    chargedbackAt: DatetimeUTC | None = None
    canceledAt: DatetimeUTC | None = None
    pix: CaktoPixData | None = None


class CaktoWebhookPayload(BaseModel):
    """Payload completo do webhook da Cakto."""
    
    # TODO: Adicionar tratamento para eventos desconhecidos
    secret: str
    event: Literal[
        "pix_gerado",
        "purchase_approved",
        "refund",
    ]
    data: CaktoWebhookData


__all__ = [
    "WebhookEventRead",
    "WebhookResponse",
    "CaktoWebhookData",
    "CaktoWebhookPayload",
]
