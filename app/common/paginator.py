"""
Paginador
"""

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.sql import Select


class Paginator[T]:

    def __init__(self, session: AsyncSession):
        self.session = session

    async def fetch_page(
        self,
        stmt: Select[tuple[T, ...]],
        *,
        page: int,
        page_size: int,
    ) -> list[T]:

        offset = (page - 1) * page_size
        page_stmt = stmt.offset(offset).limit(page_size)

        result = await self.session.execute(page_stmt)
        return list(result.scalars().all())

    async def count[_T](self, stmt: Select[tuple[_T, ...]]) -> int:
        count_stmt = select(func.count()).select_from(stmt.subquery())
        result = await self.session.execute(count_stmt)
        return result.scalar_one()

    async def paginate(
        self,
        stmt: Select[tuple[T, ...]],
        *,
        page: int,
        page_size: int,
    ) -> tuple[list[T], int]:
        
        items = await self.fetch_page(stmt, page=page, page_size=page_size)
        total = await self.count(stmt)

        return items, total
