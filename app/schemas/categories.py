from pydantic import BaseModel
from app.core.types.common import Id, Description, ColorHex


class CategoryCreate(BaseModel):
    """Representa os dados necessários para criar uma categoria de transação."""

    name: Description
    type: str
    cor_hexa: ColorHex | None = None


class CategoryRead(BaseModel):
    """Representa os dados de uma categoria de transação."""
    
    id: Id
    name: Description
    type: str
    cor_hexa: ColorHex
