"""
Schemas for Cakto authentication integration.
"""

from pydantic import BaseModel


class LoginRequest(BaseModel):
    """Request model for Cakto login."""

    client_id: str
    client_secret: str


class LoginResponse(BaseModel):
    """Response model for Cakto login."""

    access_token: str
    expires_in: int
    token_type: str
    scope: str
