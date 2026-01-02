import asyncio
from typing import TypeVar

from pydantic import BaseModel

from app.repositories.base import BaseRepository
from app.schemas.transactions import TransactionCreate
from app.schemas.common import QueryPaginated, ResponsePaginated


ModelType = TypeVar("ModelType", bound=BaseModel)


class BaseService:

    def __init__(
        self,
        repo: BaseRepository[ModelType],
        paginated_model: ResponsePaginated[ModelType]
    ) -> None:
        
        self.repo = repo
        self.paginated_model = paginated_model
    
    async def get_paginated(
        self,
        filters: QueryPaginated,
        page: int = 1,
        page_size: int = 20,
    ) -> ResponsePaginated[ModelType]:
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
        transactions = await self.repo.get_all(
            filters=filters,
            page_size=page_size,
            page=page,
        )

        return self.paginated_model(
            items=transactions,
            total=total,
            page=page,
            page_size=page_size,
        )
    
    async def create(
        self, 
        transaction_create: TransactionCreate,
    ) -> ModelType:
        
        return await self.repo.create_from_schema(
            schema=transaction_create
        )
