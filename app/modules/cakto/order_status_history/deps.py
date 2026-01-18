"""Dependências para Cakto."""

from typing import Annotated

from fastapi import Depends

from app.db.deps import DBSession
from app.modules.cakto.order_status_history.repository import (
    OrderStatusHistoryRepository,
)
from app.modules.cakto.order_status_history.service import OrderStatusHistoryService


def get_order_status_history_repository(db: DBSession) -> OrderStatusHistoryRepository:
    """Factory para criar OrderStatusHistoryRepository."""
    return OrderStatusHistoryRepository(db=db)


OrderStatusHistoryRepositoryDep = Annotated[
    OrderStatusHistoryRepository,
    Depends(get_order_status_history_repository),
]


def get_cakto_order_status_history_service(
    repo: OrderStatusHistoryRepositoryDep,
) -> OrderStatusHistoryService:
    """Factory para criar OrderStatusHistoryService (processamento de históricos de status de pedidos)."""

    return OrderStatusHistoryService(repo=repo)


OrderStatusHistoryServiceDep = Annotated[
    OrderStatusHistoryService, Depends(get_cakto_order_status_history_service)
]

__all__ = [
    "OrderStatusHistoryRepositoryDep",
    "OrderStatusHistoryServiceDep",
]
