from httpx import Response

from app.schemas.categories import (
    CategoryCreate,
    CategoryRead,
    QueryCategories,
    PaginatedCategories,
)
from .base import BaseAPIClient


class Categories(BaseAPIClient):
    """API client for category-related endpoints."""

    def create(
        self,
        payload: CategoryCreate,
        headers: dict | None = None,
    ) -> Response:
        """Create a new category."""
        return self.post(
            url='/categories/',
            headers=headers,
            body=payload,
        )

    def list(
        self,
        headers: dict | None = None,
        params: dict | None = None,
    ) -> Response:
        """List all categories with optional filters."""
        return self.get(
            url='/categories/',
            headers=headers,
            params=params,
        )

    def get_by_id(
        self,
        cat_id: int,
        headers: dict | None = None,
    ) -> Response:
        """Get a category by ID."""
        return self.get(
            url=f'/categories/{cat_id}',
            headers=headers,
        )

    def delete(
        self,
        cat_id: int,
        headers: dict | None = None,
    ) -> Response:
        """Delete a category by ID."""
        return super().delete(
            url=f'/categories/{cat_id}',
            headers=headers,
        )
