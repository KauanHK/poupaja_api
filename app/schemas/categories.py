from pydantic import BaseModel
from pydantic import ConfigDict


class CategoryCreate(BaseModel):
    descricao: str
    cor_hexa: str | None = None


class CategoryRead(BaseModel):
    id: int
    descricao: str
    cor_hexa: str | None = None

    model_config = ConfigDict(from_attributes=True)
