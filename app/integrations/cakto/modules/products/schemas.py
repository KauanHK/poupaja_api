"""Schemas Pydantic para respostas da API de produtos da Cakto."""

from decimal import Decimal
from pydantic import BaseModel


class CaktoProductCategory(BaseModel):
    """Schema para categoria de produto."""

    id: str
    name: str


class CaktoProductDetail(BaseModel):
    """Schema para produto da Cakto."""

    id: str
    name: str
    image: str
    description: str
    price: Decimal
    type: str
    contentDeliveries: list[str]
    emailAccessLink: str | None = None
    salesPage: str
    status: str
    paymentMethods: list[str]
    category: CaktoProductCategory


class CaktoProductsResponse(BaseModel):
    """Schema para resposta paginada de produtos da Cakto."""

    count: int
    next: str | None = None
    previous: str | None = None
    results: list[CaktoProductDetail]
