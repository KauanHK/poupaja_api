from __future__ import annotations
from typing import Any, TypeAlias

from app.core.exceptions import NotFound, MultipleResultsFound

from sqlalchemy import select, func
from sqlalchemy.engine import Result
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.sql import Select
from sqlalchemy.exc import NoResultFound, MultipleResultsFound

SelectStmt: TypeAlias = Select[tuple[Any, ...]]


class SessionManager[T]:
    """
    Repositório base para operações comuns de banco de dados.
    """

    def __init__(self, session: AsyncSession):
        """
        Inicializa o repositório com uma sessão assíncrona do SQLAlchemy.

        Args:
            session (AsyncSession): Sessão assíncrona do SQLAlchemy.
        """

        self._session = session

    @property
    def session(self) -> AsyncSession:
        return self._session

    async def commit(self) -> None:
        """Realiza o commit da sessão atual."""
        try:
            await self.session.commit()
        except Exception:
            await self.session.rollback()
            raise

    async def flush(self) -> None:
        """Envia as alterações pendentes para o banco de dados sem realizar commit."""
        await self.session.flush()

    async def refresh(self, instance: T) -> None:
        """Atualiza a instância com os dados mais recentes do banco de dados."""
        await self.session.refresh(instance)

    def add(self, instance: T) -> None:
        self.session.add(instance)

    async def delete(self, instance: T) -> None:
        await self.session.delete(instance)

    async def execute(self, stmt: SelectStmt) -> Result[Any]:
        return await self.session.execute(stmt)
    
    async def scalar_one(self, stmt: Select[tuple[T]]) -> T:
        result = await self.session.execute(stmt)
        try:
            return result.scalar_one()
        except NoResultFound as exc:
            raise NotFound("Registro não encontrado.") from exc
        except MultipleResultsFound as exc:
            raise MultipleResultsFound(
                "Múltiplos registros encontrados quando apenas um era esperado."
            ) from exc

    async def scalar_one_or_none(self, stmt: Select[tuple[T]]) -> T | None:
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def scalars(self, stmt: Select[tuple[T]]) -> list[T]:
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def count(self, stmt: SelectStmt) -> int:
        """
        Conta o total de registros de uma query arbitrária,
        preservando filtros, joins e distinct.
        """
        count_stmt = select(func.count()).select_from(stmt.subquery())
        result = await self.session.execute(count_stmt)
        return result.scalar_one()
