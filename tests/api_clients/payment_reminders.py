"""API Client para testes de lembretes de pagamento."""

from httpx import Response
from pydantic import BaseModel

from tests.api_clients.base import BaseAPIClient


class PaymentReminders(BaseAPIClient):
    """Client para endpoints de lembretes de pagamento."""

    async def create(
        self,
        payload: BaseModel | dict,
        headers: dict | None = None,
    ) -> Response:
        """Cria um novo lembrete de pagamento."""
        return await self.post(
            url="/payment-reminders/",
            body=payload,
            headers=headers,
        )

    async def list(
        self,
        params: dict | None = None,
        headers: dict | None = None,
    ) -> Response:
        """Lista lembretes de pagamento com paginação."""
        return await self.get(
            url="/payment-reminders/",
            params=params,
            headers=headers,
        )

    async def get_by_id(
        self,
        reminder_id: int,
        headers: dict | None = None,
    ) -> Response:
        """Obtém um lembrete por ID."""
        return await self.get(
            url=f"/payment-reminders/{reminder_id}",
            headers=headers,
        )

    async def delete(
        self,
        reminder_id: int,
        headers: dict | None = None,
    ) -> Response:
        """Deleta um lembrete de pagamento."""
        return await self.request(
            method="DELETE",
            url=f"/payment-reminders/{reminder_id}",
            headers=headers,
        )

    async def get_by_payment_id(
        self,
        payment_id: int,
        headers: dict | None = None,
    ) -> Response:
        """Obtém todos os lembretes de um pagamento."""
        return await self.get(
            url=f"/payment-reminders/payment/{payment_id}",
            headers=headers,
        )
