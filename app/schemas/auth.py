from pydantic import BaseModel, Field
from pydantic import ConfigDict


class Token(BaseModel):
    """Representa um token de autenticação."""

    access_token: str
    token_type: str = "bearer"
    user_id: int


class LoginIn(BaseModel):
    """Representa os dados de entrada para login."""
    
    username: str = Field(..., description="email or phone")
    password: str

    model_config = ConfigDict()
