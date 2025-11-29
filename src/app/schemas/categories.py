from pydantic import BaseModel
from pydantic import ConfigDict


class CategoryCreate(BaseModel):
    """Representa os dados necessários para criar uma categoria de transação."""

    descricao: str
    cor_hexa: str | None = None


class CategoryRead(BaseModel):
    """Representa os dados de uma categoria de transação."""
    
    id: int
    descricao: str
    cor_hexa: str | None = None

    model_config = ConfigDict(from_attributes=True)
