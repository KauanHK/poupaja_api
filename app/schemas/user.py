from datetime import datetime
from pydantic import BaseModel, EmailStr, Field, field_validator
from pydantic import ConfigDict


def _validate_password_bytes(pw: str) -> str:
    if pw is None:
        raise ValueError("password is required")
    try:
        b = pw.encode("utf-8")
    except Exception:
        raise ValueError("password must be UTF-8 encodable")
    if len(b) > 72:
        raise ValueError("password too long: must be <= 72 bytes when UTF-8 encoded")
    return pw


class UserCreate(BaseModel):
    """Representa os dados necessários para criar um usuário."""

    name: str = Field(..., max_length=255)
    phone: str = Field(..., max_length=20)
    email: EmailStr | None = None
    password: str = Field(..., min_length=6)

    _ = field_validator("password", mode="before")(_validate_password_bytes)


class UserRead(BaseModel):
    """Representa os dados de um usuário."""
    
    id: int
    name: str
    phone: str
    email: EmailStr | None = None
    created_at: datetime | None = None
    expiration: datetime | None = None

    model_config = ConfigDict(from_attributes=True)
