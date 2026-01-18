from app.integrations.cakto.modules.common.base import BaseCaktoApiService
from app.integrations.cakto.modules.products.schemas import CaktoProductsResponse


class CaktoProductsApiService(BaseCaktoApiService):

    async def get_products(self) -> CaktoProductsResponse:

        response = await self._client.get("/public_api/products/")
        response.raise_for_status()

        return CaktoProductsResponse(**response.json())
