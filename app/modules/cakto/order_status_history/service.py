"""
Order status history service for managing order status changes.
"""

from app.common.base_service import BaseService
from app.modules.cakto.order_status_history.repository import (
    OrderStatusHistoryRepository,
)
from app.modules.cakto.order_status_history.model import OrderStatusHistory
from app.modules.cakto.order_status_history.schemas import (
    OrderStatusHistoryCreate,
    OrderStatusHistoryRead,
    OrderStatusHistoryReadPaginated,
)


class OrderStatusHistoryService(
    BaseService[OrderStatusHistory, OrderStatusHistoryRead]
):

    def __init__(
        self,
        repo: OrderStatusHistoryRepository,
    ) -> None:

        super().__init__(
            repo=repo,
            schema_model=OrderStatusHistoryRead,
            paginated_model=OrderStatusHistoryReadPaginated,
        )
        self.repo: OrderStatusHistoryRepository

    async def create(
        self,
        data: OrderStatusHistoryCreate,
    ) -> OrderStatusHistory:
        """Creates a new order status history record."""

        return await self.repo.create(obj=OrderStatusHistory(**data.model_dump()))
