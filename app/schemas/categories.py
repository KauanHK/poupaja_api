from typing import Literal

from pydantic import BaseModel
from app.core.types.common import Id, Description, ColorHex


class CategoryCreate(BaseModel):
    """Representa os dados necessários para criar uma categoria de transação."""

    name: Description
    type: str
    color: ColorHex | None = None


class CategoryRead(BaseModel):
    """Representa os dados de uma categoria de transação."""

    id: Id
    name: Description
    type: str
    color: ColorHex


class QueryCategories(BaseModel):
    """Representa os parâmetros de consulta para listar categorias de transação."""

    type: Literal["income", "expense"] | None = None
