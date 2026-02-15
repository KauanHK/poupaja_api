"""
Client for Cakto orders.
"""

from dataclasses import dataclass
from typing import Any

from httpx import AsyncClient, HTTPStatusError

from app.integrations.cakto.api.auth import CaktoAuthClient
from app.modules.cakto.orders.schemas import ListOrdersQueryParams


@dataclass(frozen=True, slots=True)
class CaktoOrdersClient:
    """Client for Cakto orders."""

    client: AsyncClient
    auth_client: CaktoAuthClient

    async def list_orders(
        self,
        filters: ListOrdersQueryParams,
    ) -> dict[str, Any]:
        """List orders from Cakto."""

        access_token = await self.auth_client.login()

        response = await self.client.get(
            f"{self.auth_client.base_url}/public_api/orders/",
            params=filters.model_dump(mode="json", exclude_unset=True),
            headers={
                "Authorization": f"Bearer {access_token}"
            },
        )

        try:
            response.raise_for_status()
        except HTTPStatusError as exc:
            if exc.response.status_code == 404:
                return {
                    "last_page": True,
                }
            raise
        return response.json()
