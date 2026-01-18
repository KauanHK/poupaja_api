from pydantic import BaseModel
from sqlalchemy import Select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.cakto.order_status_history.model import OrderStatusHistory
from app.common.base_repository import BaseRepository


class OrderStatusHistoryRepository(BaseRepository[OrderStatusHistory]):

    def __init__(self, db: AsyncSession):

        super().__init__(
            db=db,
            model=OrderStatusHistory,
        )

    async def create(self, obj: OrderStatusHistory) -> OrderStatusHistory:
        self.db.add(obj)
        await self.db.flush()
        await self.db.refresh(obj)
        return obj

    def get_select(self, stmt: Select, filters: BaseModel) -> Select:
        return stmt
