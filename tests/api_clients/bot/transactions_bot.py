from httpx import Response

from app.schemas.transactions import BotTransactionCreate, TransactionRead

from .bot import BaseBot, bot_headers
from tests.api_clients.endpoints import BotEndpoints


class BotTransactions(BaseBot):

    @bot_headers
    async def create(
        self,
        *,
        payload: BotTransactionCreate,
        headers: dict | None = None,
    ) -> Response:
        """Helper para criar uma transação via bot."""
        
        return await self.client.post(
            BotEndpoints.TRANSACTIONS,
            headers=headers,
            json=payload.model_dump(mode='json'),
        )
    
    @bot_headers
    async def create_validate(
        self,
        *,
        payload: BotTransactionCreate,
        headers: dict | None = None,
    ) -> TransactionRead:
        """Cria uma transação e valida."""
        
        response = await self.create(
            payload=payload,
            headers=headers,
        )
        return self.validate(response, TransactionRead)

    @bot_headers
    async def list(
        self,
        *,
        params: dict | None = None,
        headers: dict | None = None,
    ) -> Response:
        """Helper para listar transações via bot."""
        
        return await self.client.get(
            'bot/transactions/',
            headers=headers,
            params=params,
        )
    
    @bot_headers
    async def list_validate(
        self,
        *,
        params: dict | None = None,
        headers: dict | None = None,
    ) -> list[BotTransactionCreate]:
        """Lista transações e valida."""
        
        response = await self.list(
            params=params,
            headers=headers,
        )
        return self.validate_list(response, BotTransactionCreate)

    @bot_headers
    async def get(
        self,
        *,
        transaction_id: int,
        headers: dict | None = None,
    ) -> Response:
        """Helper para obter uma transação via bot."""
        
        return await self.client.get(
            f'{BotEndpoints.TRANSACTIONS}{transaction_id}',
            headers=headers,
        )
    
    @bot_headers
    async def get_v(
        self,
        *,
        transaction_id: int,
        headers: dict | None = None,
    ) -> BotTransactionCreate:
        """Obtém uma transação e valida."""
        
        response = await self.get(
            transaction_id=transaction_id,
            headers=headers,
        )
        return self.validate(response, BotTransactionCreate)

    @bot_headers
    async def delete(
        self,
        *,
        user_id: int,
        transaction_id: int,
        headers: dict | None = None,
    ) -> Response:
        """Helper para deletar uma transação via bot."""
        
        return await self.client.delete(
            f'{BotEndpoints.TRANSACTIONS}{transaction_id}',
            headers=headers,
            params={
                'user_id': user_id,
            }
        )
