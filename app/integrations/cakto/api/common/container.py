"""
Container for dependency injection in the Cakto API integration module.
"""

from dataclasses import dataclass
from functools import lru_cache

from httpx import AsyncClient

from app.integrations.cakto.api.auth import CaktoAuthClient
from app.integrations.cakto.api.orders import CaktoOrdersClient


@dataclass(slots=True)
class CaktoAPIContainer:
    """Container for dependency injection in the Cakto API integration module."""

    auth_client: CaktoAuthClient
    orders_client: CaktoOrdersClient


@lru_cache(maxsize=1)
def get_cakto_api_container(
    client: AsyncClient,
) -> CaktoAPIContainer:
    """Factory function to create the CaktoAPIContainer."""
    
    return CaktoAPIContainer(
        auth_client=CaktoAuthClient(client),
        orders_client=CaktoOrdersClient(client),
    )
