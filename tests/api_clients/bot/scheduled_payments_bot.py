from httpx import Response

from .bot import BaseBot, bot_headers
from tests.api_clients.endpoints import BotEndpoints
from tests.utils import TransactionData


class ScheduledPaymentsBot(BaseBot):

    @bot_headers
    async def create(
        self,
        *,
        headers: dict | None = None,
        payload: TransactionData | None = None,
    ) -> Response:
        """Helper para criar uma transação via bot."""
        
        response = await self.client.post(
            BotEndpoints.SCHEDULED_PAYMENTS,
            headers=headers,
            json=payload,
        )

        return response
    
    @bot_headers
    async def list(
        self,
        *,
        headers: dict | None = None,
        params: dict | None = None,
    ) -> Response:
        """Helper para listar transações via bot."""
        
        response = await self.client.get(
            'bot/transactions/',
            headers=headers,
            params=params,
        )

        return response
    
    @bot_headers
    async def get(
        self,
        *,
        headers: dict | None = None,
        transaction_id: int,
    ) -> Response:
        """Helper para obter uma transação via bot."""
        
        response = await self.client.get(
            f'{BotEndpoints.SCHEDULED_PAYMENTS}{transaction_id}',
            headers=headers,
        )

        return response
    
    @bot_headers
    async def delete(
        self,
        *,
        headers: dict | None = None,
        user_id: int,
        transaction_id: int,
    ) -> Response:
        """Helper para deletar uma transação via bot."""
        
        response = await self.client.delete(
            f'{BotEndpoints.SCHEDULED_PAYMENTS}{transaction_id}',
            headers=headers,
            params={
                'user_id': user_id,
            }
        )

        return response
    