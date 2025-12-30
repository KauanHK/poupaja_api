from httpx import Response

from .base import BaseAPIClient

from app.schemas.user import UserCreate
from app.schemas.auth import LoginIn


class Auth(BaseAPIClient):
    """API client for authentication-related endpoints."""

    def register(
        self,
        payload: UserCreate,
        headers: dict | None = ...,
        ) -> Response:

        response = self._client.post(
            '/auth/register',
            headers=headers if headers is not ... else self._headers,
            json=payload.model_dump(mode='json', exclude_unset=True),
        )
        
        response.raise_for_status()
        return response
    
    def login(
        self,
        payload: LoginIn,
        headers: dict | None = ...,
    ) -> Response:

        response = self._client.post(
            '/auth/login',
            headers=headers if headers is not ... else self._headers,
            json=payload.model_dump(mode='json', exclude_unset=True),
        )

        response.raise_for_status()
        return response
