from datetime import datetime
from pydantic import BaseModel, EmailStr, Field
from pydantic import ConfigDict


class UserCreate(BaseModel):
    name: str = Field(..., max_length=255)
    phone: str = Field(..., max_length=20)
    email: EmailStr | None = None
    password: str = Field(..., min_length=6)


class UserRead(BaseModel):
    id: int
    name: str
    phone: str
    email: EmailStr | None = None
    created_at: datetime | None = None
    expiration: datetime | None = None

    model_config = ConfigDict(from_attributes=True)
