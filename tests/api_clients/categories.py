from httpx import Response

from app.schemas.categories import CategoryCreate
from .base import BaseAPIClient


class Categories(BaseAPIClient):
    """API client for category-related endpoints."""

    async def create(
        self,
        payload: CategoryCreate,
        headers: dict | None = None,
    ) -> Response:
        """Create a new category."""
        return await self.post(
            url='/categories/',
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
            url='/categories/',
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
            url=f'/categories/{cat_id}',
            headers=headers,
        )

    async def delete(
        self,
        cat_id: int,
        headers: dict | None = None,
    ) -> Response:
        """Delete a category by ID."""
        return await super().delete(
            url=f'/categories/{cat_id}',
            headers=headers,
        )
