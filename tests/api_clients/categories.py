from httpx import AsyncClient, Response

from app.modules.categories.schemas import CategoryCreate
from .base import BaseAPIClient


class Categories(BaseAPIClient):
    """API client for category-related endpoints."""

    def __init__(
        self,
        client: AsyncClient,
        headers: dict | None = None
    ) -> None:
    
        super().__init__(client, headers)
        self.public_url = "/public/categories"
        self.internal_url = "/internal/categories"

    async def create(
        self,
        payload: CategoryCreate,
        headers: dict | None = None,
    ) -> Response:
        """Create a new category."""
        return await self.post(
            url=self.internal_url,
            headers=headers,
            body=payload,
        )

    async def list(
        self,
        headers: dict | None = None,
        params: dict | None = None,
    ) -> Response:
        """List all categories with optional filters."""
        return await self.get(
            url=self.public_url,
            headers=headers,
            params=params,
        )

    async def get_by_id(
        self,
        cat_id: int,
        headers: dict | None = None,
    ) -> Response:
        """Get a category by ID."""
        return await self.get(
            url=f"{self.public_url}/{cat_id}",
            headers=headers,
        )

    async def delete(
        self,
        cat_id: int,
        headers: dict | None = None,
    ) -> Response:
        """Delete a category by ID."""
        return await super().delete(
            url=f"{self.internal_url}/{cat_id}",
            headers=headers,
        )
