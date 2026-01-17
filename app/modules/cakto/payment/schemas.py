"""Schemas Pydantic para Payment."""

from datetime import datetime
from decimal import Decimal
from typing import Optional
from pydantic import BaseModel, ConfigDict


class PaymentRead(BaseModel):
    """Schema de leitura de pagamento."""

    id: int
    order_id: int
    payment_method: str
    payment_method_name: str
    installments: int
    base_amount: Decimal
    discount_amount: Decimal
    amount: Decimal
    fees: Decimal
    status: str
    pix_qr_code: Optional[str]
    pix_expires_at: Optional[datetime]
    paid_at: Optional[datetime]
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class CaktoPixData(BaseModel):
    """Dados do PIX no webhook."""

    qrCode: str
    user_journey: Optional[str] = None
    expirationDate: str
