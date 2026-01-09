"""API Client para testes de pagamentos."""

from httpx import Response
from pydantic import BaseModel

from tests.api_clients.base import BaseAPIClient


class Payments(BaseAPIClient):
    """Client para endpoints de pagamentos."""

    async def create(
        self,
        payload: BaseModel | dict,
        headers: dict | None = None,
    ) -> Response:
        """Cria um novo pagamento."""
        return await self.post(
            url="/payments/",
            body=payload,
            headers=headers,
        )

    async def list(
        self,
        params: dict | None = None,
        headers: dict | None = None,
    ) -> Response:
        """Lista pagamentos com paginação."""
        return await self.get(
            url="/payments/",
            params=params,
            headers=headers,
        )

    async def get_by_id(
        self,
        payment_id: int,
        headers: dict | None = None,
    ) -> Response:
        """Obtém um pagamento por ID."""
        return await self.get(
            url=f"/payments/{payment_id}",
            headers=headers,
        )

    async def update(
        self,
        payment_id: int,
        payload: BaseModel | dict,
        headers: dict | None = None,
    ) -> Response:
        """Atualiza um pagamento."""
        return await self.patch(
            url=f"/payments/{payment_id}",
            body=payload,
            headers=headers,
        )

    async def delete(
        self,
        payment_id: int,
        headers: dict | None = None,
    ) -> Response:
        """Deleta um pagamento."""
        return await self.request(
            method="DELETE",
            url=f"/payments/{payment_id}",
            headers=headers,
        )
