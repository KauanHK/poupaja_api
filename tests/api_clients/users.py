from httpx import Response

from .base import BaseAPIClient


class Users(BaseAPIClient):
    """API client for user-related endpoints."""

    async def list(
        self,
        headers: dict | None = None,
        params: dict | None = None,
    ) -> Response:
        
        return await self.get(
            url='/users/',
            headers=headers,
            params=params,
        )

    async def get_me(
        self,
        headers: dict | None = None,
    ) -> Response:

        return await self.get(
            url='/users/me',
            headers=headers,
        )
    
    async def find(
        self,
        headers: dict | None = None,
        params: dict | None = None,
    ) -> Response:

        return await self.get(
            url='/users/find',
            headers=headers,
            params=params,
        )

    async def get_by_id(
        self,
        user_id: int,
        headers: dict | None = None,
    ) -> Response:

        return await self.get(
            url=f'/users/{user_id}',
            headers=headers,
        )
    
    async def update(
        self,
        user_id: int,
        payload: dict,
        headers: dict | None = None,
    ) -> Response:

        return await self.put(
            url=f'/users/{user_id}',
            headers=headers,
            body=payload,
        )

    async def delete(
        self,
        user_id: int,
        headers: dict | None = None,
    ) -> Response:

        return await super().delete(
            url=f'/users/{user_id}',
            headers=headers,
        )
