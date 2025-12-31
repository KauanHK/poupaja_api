from typing import Annotated, Generic, TypeVar

from pydantic import (
    BaseModel,
    ConfigDict,
    PositiveInt,
    Field,
    computed_field
)

Page = Annotated[
    PositiveInt,
    Field(
        description="Número da página",
    )
]

PageSize = Annotated[
    PositiveInt,
    Field(
        description="Número de itens por página",
        le=100
    )
]


class QueryPaginated(BaseModel):
    """Schema para lista paginada genérica."""

    page: Page = 1
    page_size: PageSize = 20
    
    @computed_field
    @property
    def offset(self) -> int:
        """Calcula o offset baseado na página."""
        return (self.page - 1) * self.page_size
    
    @computed_field
    @property
    def limit(self) -> int:
        """Alias para page_size."""
        return self.page_size
    
    model_config = ConfigDict(from_attributes=True)


T = TypeVar('T')


class ResponsePaginated(BaseModel, Generic[T]):
    """Schema para resposta paginada genérica."""

    items: list[T] = Field(description="Lista de itens da página atual")
    total: int = Field(description="Total de registros no banco")
    page: Page = Field(description="Página atual")
    page_size: PageSize = Field(description="Itens por página")
    
    @computed_field
    @property
    def total_pages(self) -> int:
        """Calcula o total de páginas."""
        if self.page_size == 0:
            return 0
        return (self.total + self.page_size - 1) // self.page_size
    
    @computed_field
    @property
    def has_next(self) -> bool:
        """Indica se há próxima página."""
        return self.page < self.total_pages
    
    @computed_field
    @property
    def has_previous(self) -> bool:
        """Indica se há página anterior."""
        return self.page > 1
    
    model_config = ConfigDict(from_attributes=True)
