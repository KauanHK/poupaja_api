"""
Dependências comuns para a integração do Cakto.
"""

from typing import Annotated, AsyncGenerator

from fastapi import Depends
from httpx import AsyncClient


async def get_cakto_client() -> AsyncGenerator[AsyncClient, None]:
    """Dependência para obter o cliente HTTP do Cakto."""
    async with AsyncClient() as client:
        yield client


CaktoClientDep = Annotated[AsyncClient, Depends(get_cakto_client)]
