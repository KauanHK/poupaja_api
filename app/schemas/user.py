from datetime import datetime
from pydantic import BaseModel, EmailStr, Field
from pydantic import ConfigDict


class UserCreate(BaseModel):
    """Representa os dados necessários para criar um usuário."""

    name: str = Field(..., max_length=255)
    phone: str = Field(..., max_length=20)
    email: EmailStr
    password: str = Field(..., min_length=6)
    expiration: datetime
    is_admin: bool = False


class UserRead(BaseModel):
    """Representa os dados de um usuário."""
    
    id: int
    name: str
    phone: str
    email: EmailStr
    created_at: datetime
    expiration: datetime
    is_admin: bool

    model_config = ConfigDict(from_attributes=True)
