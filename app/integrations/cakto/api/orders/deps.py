"""
Dependências para a integração de pedidos do Cakto.
"""

from typing import Annotated

from fastapi import Depends

from app.integrations.cakto.api.auth.deps import CaktoAuthClientDep
from app.integrations.cakto.common.deps import CaktoClientDep
from app.integrations.cakto.api.orders.client import CaktoOrdersClient


def get_cakto_orders_client(
    client: CaktoClientDep,
    auth_client: CaktoAuthClientDep,
) -> CaktoOrdersClient:
    """Dependência para obter o cliente de pedidos do Cakto."""
    return CaktoOrdersClient(
        client=client,
        auth_client=auth_client,
    )


CaktoOrdersClientDep = Annotated[
    CaktoOrdersClient,
    Depends(get_cakto_orders_client)
]
