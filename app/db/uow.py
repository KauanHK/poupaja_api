"""
Unit of Work (UoW) module.
"""

from sqlalchemy.exc import IntegrityError as SQLAlchemyIntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AlreadyExists


class UnitOfWork:

    def __init__(self, session: AsyncSession):
        self.session = session

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc, tb):

        if exc:
            await self.session.rollback()
            if isinstance(exc, SQLAlchemyIntegrityError):
                raise AlreadyExists("Registro já existe") from exc
            return

        try:
            await self.session.commit()
        except SQLAlchemyIntegrityError as exc:
            await self.session.rollback()
            raise AlreadyExists("Registro já existe") from exc
