"""Schemas Pydantic para Order."""

from datetime import datetime
from decimal import Decimal
from typing import Optional
from pydantic import BaseModel, ConfigDict


class OrderRead(BaseModel):
    """Schema de leitura de pedido."""

    id: int
    user_id: Optional[int]
    customer_id: int
    external_order_id: str
    ref_id: str
    checkout_id: int
    offer_id: str
    offer_name: str
    product_id: str
    product_name: str
    base_amount: Decimal
    discount_amount: Decimal
    final_amount: Decimal
    coupon_code: Optional[str]
    subscription_id: Optional[str]
    status: str
    utm_source: Optional[str]
    utm_medium: Optional[str]
    utm_campaign: Optional[str]
    created_at: datetime
    updated_at: datetime
    paid_at: Optional[datetime]

    model_config = ConfigDict(from_attributes=True)


class CaktoOfferData(BaseModel):
    """Dados da oferta no webhook."""

    id: str
    image: Optional[str] = None
    name: str
    price: Decimal


class CaktoProductData(BaseModel):
    """Dados do produto no webhook."""

    name: str
    id: str
    short_id: str
    supportEmail: Optional[str] = None
    type: str
    invoiceDescription: Optional[str] = None


class CaktoCommissionData(BaseModel):
    """Dados de comissão no webhook."""

    user: str
    totalAmount: Decimal
    percentage: Decimal
    type: str
