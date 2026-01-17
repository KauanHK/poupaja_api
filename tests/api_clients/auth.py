from httpx import Response

from .base import BaseAPIClient

from app.modules.users.schemas import UserCreate
from app.modules.auth.schemas import LoginIn


class Auth(BaseAPIClient):
    """API client for authentication-related endpoints."""

    async def register(
        self,
        payload: UserCreate,
        headers: dict | None = None,
    ) -> Response:

        return await self.post(
            "/internal/auth/register",
            headers=headers,
            body=payload,
        )

    async def login(
        self,
        payload: LoginIn,
        headers: dict | None = None,
    ) -> Response:

        return await self.post(
            "/public/auth/login",
            headers=headers,
            body=payload,
        )
