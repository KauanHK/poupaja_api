from httpx import AsyncClient, Response

from tests.api_clients.bot.types import BotHeaders
from tests.api_clients.endpoints import BotEndpoints
from tests.utils import TransactionData

from functools import wraps
from typing import Any, Callable, TypeVar, ParamSpec, Concatenate, Coroutine

P = ParamSpec('P')
T = TypeVar('T')


def _bot_headers(
    func: Callable[Concatenate[TransactionsBot, P], Coroutine[Any, Any, T]]
) -> Callable[Concatenate[TransactionsBot, P], Coroutine[Any, Any, T]]:
    """Decorator para garantir que o header do bot seja passado."""
    
    @wraps(func)
    async def wrapper(self: TransactionsBot, *args: P.args, **kwargs: P.kwargs) -> T:
        if 'headers' not in kwargs:
            kwargs['headers'] = self.default_headers
        return await func(self, *args, **kwargs)
    
    return wrapper


class TransactionsBot:

    def __init__(
        self,
        client: AsyncClient,
        default_headers: BotHeaders,
    ) -> None:
        
        self.client = client
        self.default_headers = default_headers

    @_bot_headers
    async def create(
        self,
        *,
        headers: dict | None = None,
        payload: TransactionData | None = None,
    ) -> Response:
        """Helper para criar uma transação via bot."""
        
        response = await self.client.post(
            BotEndpoints.TRANSACTIONS,
            headers=headers,
            json=payload,
        )

        return response
    
    @_bot_headers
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
    
    @_bot_headers
    async def get(
        self,
        *,
        headers: dict | None = None,
        transaction_id: int,
    ) -> Response:
        """Helper para obter uma transação via bot."""
        
        response = await self.client.get(
            f'{BotEndpoints.TRANSACTIONS}{transaction_id}',
            headers=headers,
        )

        return response
    
    @_bot_headers
    async def delete(
        self,
        *,
        headers: dict | None = None,
        user_id: int,
        transaction_id: int,
    ) -> Response:
        """Helper para deletar uma transação via bot."""
        
        response = await self.client.delete(
            f'{BotEndpoints.TRANSACTIONS}{transaction_id}',
            headers=headers,
            params={
                'user_id': user_id,
            }
        )

        return response
    