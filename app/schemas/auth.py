from pydantic import BaseModel, Field
from pydantic import ConfigDict
from app.core.types.user import EmailOrPhone, PlainPassword
from app.core.types.common import Id
from app.core.types.token import AccessToken, TokenType


class Token(BaseModel):
    """Representa um token de autenticação."""

    access_token: AccessToken
    token_type: TokenType = "bearer"
    user_id: Id


class LoginIn(BaseModel):
    """Representa os dados de entrada para login."""
    
    username: EmailOrPhone
    password: PlainPassword
