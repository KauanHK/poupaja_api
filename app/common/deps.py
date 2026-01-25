"""
Dependências comuns.
"""

from typing import Annotated, AsyncGenerator

from fastapi import Depends

from app.db.deps import DBSession
from app.common.uow import UnitOfWork


async def get_uow(
    session: DBSession,
) -> AsyncGenerator[UnitOfWork, None]:
    """Factory para criar UnitOfWork."""
    async with UnitOfWork(session=session) as uow:
        yield uow


UnitOfWorkDep = Annotated[UnitOfWork, Depends(get_uow)]
