from pydantic import BaseModel, ConfigDict, computed_field

from app.common.types.response import (
    Items,
    Page,
    PageSize,
    TotalItems,
    TotalPages,
)


class QueryPaginated(BaseModel):
    """Schema para lista paginada genérica."""

    page: Page = 1
    page_size: PageSize = 20

    model_config = ConfigDict(from_attributes=True)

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
    
    def filters_only(self) -> dict:
        own_fields = self.__class__.__annotations__.keys()
        data = self.model_dump(exclude_unset=True)
        return {k: v for k, v in data.items() if k in own_fields}


class ResponsePaginated[T](BaseModel):
    """Schema para resposta paginada genérica."""

    items: Items[T]
    total: TotalItems
    page: Page
    page_size: PageSize

    model_config = ConfigDict(from_attributes=True)

    @computed_field
    @property
    def total_pages(self) -> TotalPages:
        return (self.total + self.page_size - 1) // self.page_size

    @computed_field
    @property
    def has_next(self) -> bool:
        """Indica se há próxima página."""
        return self.total_pages > 0 and self.page < self.total_pages
