"""API Client para testes de scheduled payments."""

from httpx import AsyncClient, Response
from pydantic import BaseModel

from tests.api_clients.base import BaseAPIClient


class ScheduledPayments(BaseAPIClient):
    """Client para endpoints de pagamentos agendados."""

    def __init__(self, client: AsyncClient, headers: dict | None = None) -> None:
        super().__init__(client, headers)
        self.url = "/scheduled_payments"

    async def list(
        self,
        skip: int = 0,
        limit: int = 10,
        headers: dict | None = None,
    ) -> Response:
        """Lista todos os pagamentos agendados."""
        params = {"skip": skip, "limit": limit}
        return await self.get(
            url=self.url,
            params=params,
            headers=headers,
        )

    async def create(
        self,
        payload: BaseModel | dict,
        headers: dict | None = None,
    ) -> Response:
        """Cria um novo pagamento agendado."""
        return await self.post(
            url=self.url,
            body=payload,
            headers=headers,
        )

    async def get(
        self,
        sp_id: int,
        headers: dict | None = None,
    ) -> Response:
        """Obtém um pagamento agendado específico."""
        return await self.get(
            url=f"{self.url}/{sp_id}",
            headers=headers,
        )

    async def delete(
        self,
        sp_id: int,
        headers: dict | None = None,
    ) -> Response:
        """Deleta um pagamento agendado."""
        return await super().delete(
            url=f"{self.url}/{sp_id}",
            headers=headers,
        )
