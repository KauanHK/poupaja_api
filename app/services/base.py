from typing import TypeVar, Generic

from pydantic import BaseModel

from app.db.base import Base
from app.repositories.base import BaseRepository
from app.schemas.common import QueryPaginated, ResponsePaginated

_ModelType = TypeVar("_ModelType", bound=Base)
_SchemaType = TypeVar("_SchemaType", bound=BaseModel)


class BaseService(Generic[_ModelType, _SchemaType]):

    def __init__(
        self,
        repo: BaseRepository[_ModelType],
        schema_model: type[_SchemaType],
        paginated_model: type[ResponsePaginated[_SchemaType]],
    ) -> None:

        self.repo = repo
        self.schema_model = schema_model
        self.paginated_model = paginated_model

    async def get_paginated(
        self,
        filters: QueryPaginated,
        page: int = 1,
        page_size: int = 20,
    ) -> ResponsePaginated[_SchemaType]:
        """
        Retorna usuários paginados.

        Args:
            filters: Filtros opcionais.
            page: Número da página.
            page_size: Itens por página.

        Returns:
            dict: {items, total, page, page_size, total_pages}
        """

        page = max(page, 1)
        page_size = min(max(page_size, 1), 100)

        total = await self.repo.count(filters=filters)
        items = await self.repo.get_all(
            filters=filters,
            page_size=page_size,
            page=page,
        )

        items = [self.schema_model.model_validate(item) for item in items]

        return self.paginated_model(
            items=items,
            total=total,
            page=page,
            page_size=page_size,
        )
