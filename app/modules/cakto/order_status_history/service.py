"""
Order status history service for managing order status changes.
"""

from app.modules.cakto.order_status_history.repository import (
    OrderStatusHistoryRepository,
)
from app.modules.cakto.order_status_history.model import OrderStatusHistory
from app.modules.cakto.order_status_history.schemas import (
    OrderStatusHistoryCreate,
)


class OrderStatusHistoryService:

    def __init__(
        self,
        repo: OrderStatusHistoryRepository,
    ) -> None:

        self.repo = repo

    async def create(
        self,
        data: OrderStatusHistoryCreate,
    ) -> OrderStatusHistory:
        """Creates a new order status history record."""

        return await self.repo.create(obj=OrderStatusHistory(**data.model_dump()))
