from pydantic import BaseModel, ConfigDict, Field, computed_field

from app.common.types.common import (
    Id,
    Description,
    ColorHex,
    PageSize,
    Page,
)
from app.common.types.transaction import TransactionType
from app.common.types.category import NameContainsStr
from app.common.schemas import ResponsePaginated


class CategoryCreate(BaseModel):
    """Representa os dados necessários para criar uma categoria de transação."""

    name: Description
    type: TransactionType
    color: ColorHex | None = None


class CategoryRead(BaseModel):
    """Representa os dados de uma categoria de transação."""

    id: Id
    name: Description
    type: TransactionType
    color: ColorHex | None

    model_config = ConfigDict(from_attributes=True)


class QueryCategories(BaseModel):
    """Filtros para consulta de categorias."""

    page: Page = 1
    page_size: PageSize = 20

    type: TransactionType | None = None
    name_contains: NameContainsStr | None = None


PaginatedCategories = ResponsePaginated[CategoryRead]
