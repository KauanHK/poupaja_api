from typing import Annotated, AsyncGenerator

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.uow import UnitOfWork
from app.db.session import get_db

DBSession = Annotated[AsyncSession, Depends(get_db)]


def get_uow(
    session: DBSession,
) -> UnitOfWork:
    """Factory para criar UnitOfWork."""

    return UnitOfWork(session=session)


UnitOfWorkDep = Annotated[UnitOfWork, Depends(get_uow)]
