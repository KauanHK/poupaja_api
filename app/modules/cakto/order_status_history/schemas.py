"""
Schemas for Order Status History.
"""

from datetime import datetime
from pydantic import BaseModel

from app.common.schemas import ResponsePaginated
from app.common.types.common import Id


class OrderStatusHistoryCreate(BaseModel):
    """Schema for Order Status History."""

    order_id: str
    old_status: str | None = None
    new_status: str


class OrderStatusHistoryRead(BaseModel):
    """Schema for reading Order Status History."""

    id: Id
    order_id: Id
    old_status: str | None = None
    new_status: str
    created_at: datetime


OrderStatusHistoryReadPaginated = ResponsePaginated[OrderStatusHistoryRead]
