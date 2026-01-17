from httpx import AsyncClient, Response

from app.modules.transactions.schemas import TransactionCreate, TransactionUpdate
from .base import BaseAPIClient


class Transactions(BaseAPIClient):
    """API client para transações."""

    def __init__(
        self,
        client: AsyncClient,
        headers: dict | None = None
    ) -> None:
        
        super().__init__(client, headers)
        self.public_url = "/public/transactions"

    async def create(
        self,
        payload: TransactionCreate | dict,
        headers: dict | None = None,
    ) -> Response:
        """Cria uma transação."""
        return await self.post(self.public_url, headers=headers, body=payload)

    async def list(
        self,
        headers: dict | None = None,
        params: dict | None = None,
    ) -> Response:
        """Lista transações."""
        return await self.get(self.public_url, headers=headers, params=params)

    async def get_by_id(
        self,
        transaction_id: int,
        headers: dict | None = None,
    ) -> Response:
        """Busca transação por ID."""
        return await self.get(f"{self.public_url}/{transaction_id}", headers=headers)

    async def update(
        self,
        transaction_id: int,
        payload: TransactionUpdate | dict,
        headers: dict | None = None,
    ) -> Response:
        """Atualiza transação."""
        return await self.patch(
            f"{self.public_url}/{transaction_id}", headers=headers, body=payload
        )

    async def delete(
        self,
        transaction_id: int,
        headers: dict | None = None,
    ) -> Response:
        """Deleta transação."""
        return await super().delete(f"{self.public_url}/{transaction_id}", headers=headers)