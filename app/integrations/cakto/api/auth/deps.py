"""
Dependências para a integração de autenticação do Cakto.
"""

from functools import lru_cache
from typing import Annotated

from fastapi import Depends

from app.integrations.cakto.api.auth.client import CaktoAuthClient
from app.integrations.cakto.common.deps import CaktoClientDep
from app.core.config import settings


@lru_cache(maxsize=1)
def get_cakto_auth_client(
    client: CaktoClientDep,
) -> CaktoAuthClient:
    """Dependência para obter o cliente de autenticação do Cakto."""
    return CaktoAuthClient(
        client=client,
        client_id=settings.CAKTO_CLIENT_ID,
        client_secret=settings.CAKTO_CLIENT_SECRET,
        base_url=settings.CAKTO_BASE_URL,
    )


CaktoAuthClientDep = Annotated[CaktoAuthClient, Depends(get_cakto_auth_client)]
