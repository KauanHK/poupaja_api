from pydantic import BaseModel, ConfigDict, Field

from app.core.types.common import Id, Description, ColorHex
from app.core.types.transaction import TransactionType
from app.core.types.category import NameContainsStr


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
    color: ColorHex

    model_config = ConfigDict(from_attributes=True)


class QueryCategories(BaseModel):
    """Filtros para consulta de categorias."""

    type: TransactionType | None = None
    name_contains: NameContainsStr | None = None
