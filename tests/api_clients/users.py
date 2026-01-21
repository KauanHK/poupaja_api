from httpx import AsyncClient, Response

from .base import BaseAPIClient


class Users(BaseAPIClient):
    """API client for user-related endpoints."""

    def __init__(self, client: AsyncClient, headers: dict | None = None) -> None:

        super().__init__(client=client, headers=headers)
        self.public_url = "/public/users"
        self.internal_url = "/internal/users"

    async def list(
        self,
        headers: dict | None = None,
        params: dict | None = None,
    ) -> Response:

        return await self.get(
            url=f"{self.internal_url}/",
            headers=headers,
            params=params,
        )

    async def get_me(
        self,
        headers: dict | None = None,
    ) -> Response:

        return await self.get(
            url=f"{self.public_url}/me",
            headers=headers,
        )

    async def find(
        self,
        headers: dict | None = None,
        params: dict | None = None,
    ) -> Response:

        return await self.get(
            url=f"{self.internal_url}/find",
            headers=headers,
            params=params,
        )

    async def get_by_id(
        self,
        user_id: int,
        headers: dict | None = None,
    ) -> Response:

        return await self.get(
            url=f"{self.internal_url}/{user_id}",
            headers=headers,
        )

    async def update(
        self,
        user_id: int,
        payload: dict,
        headers: dict | None = None,
    ) -> Response:

        return await self.put(
            url=f"{self.internal_url}/{user_id}",
            headers=headers,
            body=payload,
        )

    async def delete(
        self,
        user_id: int,
        headers: dict | None = None,
    ) -> Response:

        return await super().delete(
            url=f"{self.internal_url}/{user_id}",
            headers=headers,
        )

    async def activate(
        self,
        user_id: int,
        headers: dict | None = None,
    ) -> Response:

        return await self.post(
            url=f"{self.internal_url}/{user_id}/activate",
            headers=headers,
        )

    async def deactivate(
        self,
        user_id: int,
        headers: dict | None = None,
    ) -> Response:

        return await self.post(
            url=f"{self.internal_url}/{user_id}/deactivate",
            headers=headers,
        )
