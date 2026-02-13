"""Schemas Pydantic para respostas da API Cakto."""

from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel


class CaktoCategory(BaseModel):
    """Schema para categoria de produto."""

    id: str
    name: str


class CaktoProduct(BaseModel):
    """Schema para produto da Cakto."""

    id: str
    name: str
    image: str
    description: str
    price: Decimal
    type: str
    contentDeliveries: list[str]
    emailAccessLink: str
    salesPage: str
    status: str
    paymentMethods: list[str]
    category: CaktoCategory


class CaktoCustomer(BaseModel):
    """Schema para dados do cliente."""

    name: str
    email: str
    birthDate: str | None = None
    phone: str
    docType: str
    docNumber: str


class CaktoAddress(BaseModel):
    """Schema para endereço."""

    country: str
    state: str
    city: str
    zipcode: str
    street: str
    neighborhood: str
    complement: str
    number: str


class CaktoCommissionedUser(BaseModel):
    """Schema para usuário com comissão."""

    id: int
    email: str


class CaktoCommission(BaseModel):
    """Schema para comissão."""

    userId: str
    type: str
    commissionPercentage: Decimal
    commissionValue: Decimal


class CaktoOrder(BaseModel):
    """Schema para pedido/transação da Cakto."""

    id: str
    refId: str
    status: str
    type: str
    offer_type: str
    baseAmount: Decimal
    discount: Decimal
    amount: Decimal
    coupon: str | None = None
    couponCode: str | None = None
    reason: str | None = None
    refund_reason: str | None = None
    product: CaktoProduct
    checkout: int
    subscription: str | None = None
    subscription_period: str | None = None
    installments: int
    paymentMethod: str
    createdAt: datetime
    due_date: datetime | None = None
    paidAt: datetime | None = None
    releaseDate: datetime | None = None
    refundedAt: datetime | None = None
    chargedbackAt: datetime | None = None
    canceledAt: datetime | None = None
    customer: CaktoCustomer
    address: CaktoAddress
    shipping: dict | None = None
    fees: Decimal
    commissionedUsers: list[CaktoCommissionedUser]
    commissions: list[CaktoCommission]
    utm_source: str
    utm_medium: str
    utm_campaign: str
    utm_term: str
    utm_content: str
    sck: str | None = None
    checkoutUrl: str


class CaktoOrdersResponse(BaseModel):
    """Schema para resposta paginada de pedidos da Cakto."""

    count: int
    next: str | None = None
    previous: str | None = None
    results: list[CaktoOrder]
