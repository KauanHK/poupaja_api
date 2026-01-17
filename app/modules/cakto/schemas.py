"""Schemas Pydantic para Cakto webhooks - Exportação centralizada."""

from datetime import datetime
from decimal import Decimal
from typing import Optional, Literal
from pydantic import BaseModel, Field

# Imports dos schemas distribuídos
from app.modules.cakto.customer.schemas import CustomerRead, CaktoCustomerData
from app.modules.cakto.order.schemas import (
    OrderRead,
    CaktoOfferData,
    CaktoProductData,
    CaktoCommissionData,
)
from app.modules.cakto.payment.schemas import PaymentRead, CaktoPixData
from app.modules.cakto.webhook_event.schemas import WebhookEventRead, WebhookResponse


# ========== Webhook Payload (usa schemas distribuídos) ==========


class CaktoWebhookData(BaseModel):
    """Dados principais do webhook."""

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
        "purchase_refunded",
        "purchase_canceled",
        "purchase_chargedback",
    ]
    data: CaktoWebhookData


# Re-export para compatibilidade
__all__ = [
    "CaktoWebhookPayload",
    "CaktoWebhookData",
    "CaktoCustomerData",
    "CaktoOfferData",
    "CaktoProductData",
    "CaktoCommissionData",
    "CaktoPixData",
    "WebhookResponse",
    "CustomerRead",
    "OrderRead",
    "PaymentRead",
    "WebhookEventRead",
]
