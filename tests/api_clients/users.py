from httpx import Response

from .base import BaseAPIClient


class Users(BaseAPIClient):
    """API client for user-related endpoints."""

    def list_users(
        self,
        headers: dict | None = None,
        params: dict | None = None,
    ) -> Response:
        
        return self.get(
            url='/users/',
            headers=headers,
            params=params,
        )

    def get_me(
        self,
        headers: dict | None = None,
    ) -> Response:

        return self.get(
            url='/users/me',
            headers=headers,
        )
    
    def find(
        self,
        headers: dict | None = None,
        params: dict | None = None,
    ) -> Response:

        return self.get(
            url='/users/find',
            headers=headers,
            params=params,
        )

    def get_user_by_id(
        self,
        user_id: int,
        headers: dict | None = None,
    ) -> Response:

        return self.get(
            url=f'/users/{user_id}',
            headers=headers,
        )
    
    def update(
        self,
        user_id: int,
        payload: dict,
        headers: dict | None = None,
    ) -> Response:

        return self.put(
            url=f'/users/{user_id}',
            headers=headers,
            body=payload,
        )

    def delete(
        self,
        user_id: int,
        headers: dict | None = None,
    ) -> Response:

        return self.delete(
            url=f'/users/{user_id}',
            headers=headers,
        )
