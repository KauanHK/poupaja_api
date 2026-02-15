from pydantic import BaseModel, ConfigDict

from app.common.types.common import DatetimeUTC
from app.common.types.cakto import CaktoOrderStatus


class ListOrdersQueryParams(BaseModel):
    """Parâmetros de consulta para listar pedidos."""

    page: int = 1
    limit: int = 10

    status: CaktoOrderStatus | None = None

    createdAt__gte: DatetimeUTC | None = None
    createdAt__lte: DatetimeUTC | None = None

    refundedAt__gte: DatetimeUTC | None = None
    refundedAt__lte: DatetimeUTC | None = None

    chargedbackAt__gte: DatetimeUTC | None = None
    chargedbackAt__lte: DatetimeUTC | None = None

    canceledAt__gte: DatetimeUTC | None = None
    canceledAt__lte: DatetimeUTC | None = None

    due_date__gte: DatetimeUTC | None = None
    due_date__lte: DatetimeUTC | None = None

    model_config = ConfigDict(from_attributes=True)
