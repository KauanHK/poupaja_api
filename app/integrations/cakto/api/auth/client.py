"""
Client for Cakto authentication.
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone

from httpx import AsyncClient

from app.integrations.cakto.api.auth.schemas import LoginRequest, LoginResponse

_access_token: str | None = None
_expires_at: datetime | None = None


@dataclass(slots=True)
class CaktoAuthClient:
    """Client for Cakto authentication."""

    client: AsyncClient
    client_id: str
    client_secret: str
    base_url: str = "https://api.cakto.com.br"

    async def login(
        self,
        client_id: str | None = None,
        client_secret: str | None = None,
    ) -> str:
        """Login to Cakto and return the access token."""

        global _access_token, _expires_at

        self._update_cached_access_token()
        if _access_token is not None:
            return _access_token

        if client_id is None:
            client_id = self.client_id
        if client_secret is None:
            client_secret = self.client_secret

        login_data = LoginRequest(
            client_id=client_id,
            client_secret=client_secret,
        )

        response = await self.client.post(
            f"{self.base_url}/public_api/token/",
            data=login_data.model_dump(mode="json"),
        )

        response.raise_for_status()
        login_response = LoginResponse.model_validate(response.json())

        if not login_response.access_token:
            raise ValueError("Failed to obtain access token from Cakto.")

        _access_token = login_response.access_token
        _expires_at = datetime.now(timezone.utc) + timedelta(
            seconds=login_response.expires_in
        )
        return _access_token

    def _update_cached_access_token(self) -> None:
        """Get the cached access token if it is still valid."""
        global _access_token, _expires_at

        if _access_token is None or _expires_at is None:
            return
        if datetime.now(timezone.utc) < _expires_at:
            return
        _access_token = None
        _expires_at = None
