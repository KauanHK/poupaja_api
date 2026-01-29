from pydantic import BaseModel, EmailStr

from app.common.types.user import EmailOrPhone, PlainPassword
from app.common.types.common import Id
from app.common.types.token import AccessToken, TokenType


class Token(BaseModel):
    """Representa um token de autenticação."""

    access_token: AccessToken
    token_type: TokenType = "bearer"
    user_id: Id


class LoginIn(BaseModel):
    """Representa os dados de entrada para login."""

    username: EmailStr
    password: PlainPassword
