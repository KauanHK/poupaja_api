from httpx import AsyncClient

from tests.api_clients.api_client import BaseAPIClient
from .types import BotHeaders
from functools import wraps
from typing import Any, Callable, TypeVar, ParamSpec, Concatenate, Coroutine

P = ParamSpec('P')
T = TypeVar('T')


def bot_headers(
    func: Callable[Concatenate[BaseBot, P], Coroutine[Any, Any, T]]
) -> Callable[Concatenate[BaseBot, P], Coroutine[Any, Any, T]]:
    """Decorator para garantir que o header do bot seja passado."""
    
    @wraps(func)
    async def wrapper(self: BaseBot, *args: P.args, **kwargs: P.kwargs) -> T:
        if 'headers' not in kwargs:
            kwargs['headers'] = self.default_headers
        return await func(self, *args, **kwargs)
    
    return wrapper


class BaseBot(BaseAPIClient):

    def __init__(
        self,
        client: AsyncClient,
        default_headers: BotHeaders,
    ) -> None:
        
        super().__init__(client)
        self.default_headers = default_headers
