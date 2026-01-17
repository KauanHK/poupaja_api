"""Schemas Pydantic para Customer."""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, EmailStr, ConfigDict


class CustomerRead(BaseModel):
    """Schema de leitura de cliente."""

    id: int
    user_id: Optional[int]
    email: str
    name: str
    phone: Optional[str]
    doc_type: Optional[str]
    doc_number: Optional[str]
    birth_date: Optional[datetime]
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class CaktoCustomerData(BaseModel):
    """Dados do cliente no webhook."""

    name: str
    email: EmailStr
    birthDate: Optional[str] = None
    phone: str
    docType: str
    docNumber: str
