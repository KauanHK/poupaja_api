"""Repository para operações com usuários."""

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, Select, func
from sqlalchemy.exc import NoResultFound
from typing import Sequence

from app.common.base_repository import BaseRepository
from app.modules.users.model import User
from app.modules.users.schemas import UserCreate, QueryUsers
from app.core.exceptions import NotFound


class UserRepository(BaseRepository[User]):
    """Repository para operações com usuários."""

    def __init__(self, db: AsyncSession) -> None:
        super().__init__(db, User)

    async def find(
        self,
        **search,
    ) -> User:
        """
        Busca usuários por nome contendo o termo de busca.

        Args:
            search_term: Termo a ser buscado no nome.
            limit: Número máximo de resultados.

        Returns:
            Sequence[User]: Usuários encontrados.
        """

        stmt = select(User)
        for k, v in search.items():
            stmt = stmt.where(getattr(User, k) == v)

        result = await self.db.execute(stmt)

        try:
            return result.scalars().one()
        except NoResultFound:
            raise NotFound("Usuário não encontrado.")

    async def get_by_name(self, name: str) -> User | None:
        """
        Busca usuário por nome.

        Args:
            name: Nome do usuário.

        Returns:
            User | None: Usuário ou None se não existir.
        """
        stmt = select(User).where(User.name.ilike(name))
        result = await self.db.execute(stmt)
        return result.scalars().first()

    def get_select(
        self,
        stmt: Select,
        filters: QueryUsers,
    ) -> Select:
        """
        Aplica filtros à query.

        Args:
            base_stmt: Statement SQL base.
            filters: Filtros a aplicar.

        Returns:
            Select: Statement com filtros aplicados.
        """

        if filters.phone is not None:
            stmt = stmt.where(User.phone == filters.phone)
        if filters.email is not None:
            stmt = stmt.where(User.email == filters.email)
        if filters.is_admin is not None:
            stmt = stmt.where(User.is_admin == filters.is_admin)
        if filters.is_verified is not None:
            stmt = stmt.where(User.is_verified == filters.is_verified)
        if filters.is_active is not None:
            stmt = stmt.where(User.is_active == filters.is_active)

        return stmt
