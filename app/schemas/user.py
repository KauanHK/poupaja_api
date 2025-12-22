from typing import Optional
from pydantic import BaseModel, ConfigDict

from app.core.types.user import Username, Email, Phone, PlainPassword
from app.core.types.common import Id, CreatedAt, UpdatedAt, DatetimeUTC


class UserBase(BaseModel):
    """
    Campos compartilhados entre Criação, Leitura e Atualização.
    """
    name: Username
    phone: Phone
    email: Email
    is_active: bool = True


class UserCreate(UserBase):
    """
    Input para criar um novo usuário.
    """
    password: PlainPassword
    expiration: DatetimeUTC
    is_admin: bool = False


class UserRead(UserBase):
    """
    Output (Resposta da API). 
    Reflete exatamente o estado no Banco de Dados.
    """
    id: Id
    
    created_at: CreatedAt
    updated_at: UpdatedAt | None = None
    last_login: DatetimeUTC | None = None
    
    is_admin: bool
    is_verified: bool
    expiration: DatetimeUTC | None = None

    model_config = ConfigDict(from_attributes=True)


class UserUpdate(BaseModel):
    """
    Input para atualização (PATCH).
    Todos os campos devem ser opcionais.
    """

    name: Username | None = None
    phone: Phone | None = None
    email: Email | None = None
    password: PlainPassword | None = None
    is_active: bool | None = None
    expiration: DatetimeUTC | None = None

    model_config = ConfigDict(from_attributes=True, extra="forbid")
