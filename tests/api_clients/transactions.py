from httpx import Response

from app.schemas.transactions import TransactionCreate, TransactionUpdate
from .base import BaseAPIClient


class Transactions(BaseAPIClient):
    """API client para transações."""

    async def create(
        self,
        payload: TransactionCreate | dict,
        headers: dict | None = None,
    ) -> Response:
        """Cria uma transação."""
        return await self.post("/transactions/", headers=headers, body=payload)

    async def list(
        self,
        headers: dict | None = None,
        params: dict | None = None,
    ) -> Response:
        """Lista transações."""
        return await self.get("/transactions/", headers=headers, params=params)

    async def get_by_id(
        self,
        transaction_id: int,
        headers: dict | None = None,
    ) -> Response:
        """Busca transação por ID."""
        return await self.get(f"/transactions/{transaction_id}", headers=headers)

    async def update(
        self,
        transaction_id: int,
        payload: TransactionUpdate | dict,
        headers: dict | None = None,
    ) -> Response:
        """Atualiza transação."""
        return await self.patch(
            f"/transactions/{transaction_id}", headers=headers, body=payload
        )

    async def delete(
        self,
        transaction_id: int,
        headers: dict | None = None,
    ) -> Response:
        """Deleta transação."""
        return await super().delete(f"/transactions/{transaction_id}", headers=headers)
