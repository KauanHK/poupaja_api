from httpx import Response

from .base import BaseAPIClient

from app.schemas.user import UserCreate
from app.schemas.auth import LoginIn


class Auth(BaseAPIClient):
    """API client for authentication-related endpoints."""

    async def register(
        self,
        payload: UserCreate,
        headers: dict | None = None,
        ) -> Response:

        return await self.post(
            '/auth/register',
            headers=headers,
            body=payload,
        )
    
    async def login(
        self,
        payload: LoginIn,
        headers: dict | None = None,
    ) -> Response:

        return await self.post(
            '/auth/login',
            headers=headers,
            body=payload,
        )
