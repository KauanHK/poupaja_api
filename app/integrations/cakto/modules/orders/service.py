"""API client for Cakto services."""

from app.integrations.cakto.modules.common.base import BaseCaktoApiService
from app.integrations.cakto.modules.orders.schemas import (
    CaktoOrdersResponse,
    CaktoOrder,
)


class CaktoOrdersApiService(BaseCaktoApiService):

    async def get_orders(self):

        response = await self._client.get("/public_api/orders/")
        response.raise_for_status()

        return CaktoOrdersResponse(**response.json())

    async def get(self, order_id: str) -> CaktoOrder:

        response = await self._client.get(f"/public_api/orders/{order_id}/")
        response.raise_for_status()

        return CaktoOrder(**response.json())
