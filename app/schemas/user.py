from pydantic import BaseModel
from pydantic import ConfigDict
from app.core.types.user import Username, Email, Phone, PlainPassword, IsAdmin
from app.core.types.common import Id, CreatedAt, DatetimeUTC


class UserBase(BaseModel):
    """Representa os dados básicos de um usuário."""
    
    name: Username
    phone: Phone
    email: Email
    expiration: DatetimeUTC


class UserCreate(BaseModel):
    """Representa os dados necessários para criar um usuário."""

    name: Username
    phone: Phone
    email: Email
    password: PlainPassword
    expiration: DatetimeUTC
    is_admin: IsAdmin


class UserRead(BaseModel):
    """Representa os dados de um usuário."""
    
    id: Id
    name: Username
    phone: Phone
    email: Email
    created_at: CreatedAt
    expiration: DatetimeUTC
    is_admin: IsAdmin

    model_config = ConfigDict(from_attributes=True)
