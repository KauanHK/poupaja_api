"""Schemas Pydantic para WebhookEvent e payloads da Cakto."""

from datetime import datetime
from decimal import Decimal
from typing import Optional, Literal
from pydantic import BaseModel, ConfigDict, EmailStr

# ===== Schemas de persistência de eventos =====


class WebhookEventRead(BaseModel):
    """Schema de leitura de evento de webhook."""

    id: int
    provider: str
    event_type: str
    external_order_id: str
    idempotency_key: str
    processed: bool
    error_count: int
    last_error: Optional[str]
    received_at: datetime
    processed_at: Optional[datetime]

    model_config = ConfigDict(from_attributes=True)


class WebhookResponse(BaseModel):
    """Resposta do webhook."""

    success: bool
    message: str
    order_id: Optional[int] = None
    event_id: Optional[int] = None


class CaktoCustomerData(BaseModel):
    """Dados do cliente no webhook."""

    name: str
    email: EmailStr
    birthDate: Optional[str] = None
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

    qrCode: str
    user_journey: str | None = None
    expirationDate: str

    model_config = ConfigDict(from_attributes=True)


class CaktoWebhookData(BaseModel):
    """Dados principais do webhook da Cakto."""

    id: str
    refId: str
    customer: CaktoCustomerData
    address: Optional[dict] = None
    shipping: Optional[dict] = None
    affiliate: str
    offer: CaktoOfferData
    offer_type: str
    product: CaktoProductData
    checkout: int
    parent_order: str
    subscription: Optional[str] = None
    subscription_period: Optional[str] = None
    checkoutUrl: str
    status: str
    baseAmount: Decimal
    discount: str
    amount: Decimal
    commissions: list[CaktoCommissionData]
    fees: Decimal
    couponCode: Optional[str] = None
    reason: Optional[str] = None
    refund_reason: Optional[str] = None
    paymentMethod: str
    paymentMethodName: str
    installments: int
    utm_source: Optional[str] = None
    utm_medium: Optional[str] = None
    utm_campaign: Optional[str] = None
    utm_term: Optional[str] = None
    utm_content: Optional[str] = None
    sck: Optional[str] = None
    fbc: Optional[str] = None
    fbp: Optional[str] = None
    createdAt: str
    due_date: Optional[str] = None
    paidAt: Optional[str] = None
    refundedAt: Optional[str] = None
    chargedbackAt: Optional[str] = None
    canceledAt: Optional[str] = None
    pix: Optional[CaktoPixData] = None


class CaktoWebhookPayload(BaseModel):
    """Payload completo do webhook da Cakto."""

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
