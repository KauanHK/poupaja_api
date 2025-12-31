from pydantic import BaseModel, ConfigDict, Field, PositiveInt


class Paginated(BaseModel):
    """Schema para lista paginada genérica."""

    items: list[BaseModel]
    total: PositiveInt = Field(description="Total de registros")
    page: PositiveInt
    page_size: PositiveInt
    total_pages: PositiveInt

    model_config = ConfigDict(from_attributes=True)
