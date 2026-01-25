"""Repository para operações com usuários."""

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, Select, func
from sqlalchemy.exc import NoResultFound

from app.common.session_manager import SessionManager
from app.common.paginator import Paginator
from app.core.exceptions import NotFound
from app.modules.users.filters import PaginationFilters, UserFind
from app.modules.users.model import User


class UserRepository:
    """Repository para operações com usuários."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.session_manager = SessionManager[User](session)
        self.paginator = Paginator[User](session=session)
    
    async def fetch_page(
        self,
        page: int,
        page_size: int,
        filters: PaginationFilters | None = None,
    ) -> list[User]:
        """
        Busca uma página de usuários com base nos filtros fornecidos.

        Args:
            page: Número da página.
            page_size: Itens por página.
            filters: Filtros para a busca.

        Returns:
            list[User]: Página de usuários encontrados.
        """

        stmt = select(User)
        if filters is not None:
           stmt = self._apply_filters(stmt, filters)

        return await self.paginator.fetch_page(
            stmt=stmt,
            page=page,
            page_size=page_size,
        )
    
    async def count(
        self,
        filters: PaginationFilters | None = None,
    ) -> int:
        """
        Conta o número de usuários com base nos filtros fornecidos.

        Args:
            filters: Filtros para a contagem.

        Returns:
            int: Número de usuários encontrados.
        """

        stmt = select(User)
        if filters is not None:
           stmt = self._apply_filters(stmt, filters)
        return await self.paginator.count(stmt=stmt)
    
    async def get_by_id(
        self,
        user_id: int,
    ) -> User:
        """
        Busca um usuário pelo ID.

        Args:
            user_id: ID do usuário.

        Returns:
            User: Usuário encontrado.
        """

        stmt = select(User).where(User.id == user_id)
        try:
            return await self.session_manager.scalar_one(stmt)
        except NoResultFound as exc:
            raise NotFound("Usuário não encontrado.") from exc

    async def get_by_email(
        self,
        email: str,
    ) -> User:
        """
        Busca usuários por nome contendo o termo de busca.

        Args:
            email: Email do usuário.

        Returns:
            User: Usuário encontrado.
        """

        stmt = select(User).where(User.email == email)
        try:
            return await self.session_manager.scalar_one(stmt)
        except NoResultFound as exc:
            raise NotFound("Usuário não encontrado.") from exc
        
    async def get_by_phone(
        self,
        phone: str,
    ) -> User:
        """
        Busca usuários por telefone.

        Args:
            phone: Telefone do usuário.

        Returns:
            User: Usuário encontrado.
        """

        stmt = select(User).where(User.phone == phone)
        try:
            return await self.session_manager.scalar_one(stmt)
        except NoResultFound as exc:
            raise NotFound("Usuário não encontrado.") from exc
    
    async def find(
        self,
        filters: UserFind,
    ) -> User:
        """
        Busca um usuário a partir de parâmetros de busca exclusivos.

        Args:
            filters: Parâmetros de busca (email ou phone).

        Returns:
            User: Usuário encontrado.

        Raises:
            NotFound: Se usuário não existe.
        """

        stmt = select(User)
        if filters.email is not None:
            stmt = stmt.where(User.email == filters.email)
        if filters.phone is not None:
            stmt = stmt.where(User.phone == filters.phone)

        try:
            return await self.session_manager.scalar_one(stmt)
        except NoResultFound as exc:
            raise NotFound("Usuário não encontrado.") from exc

    async def update(self, user: User) -> None:
        """
        Atualiza os dados de um usuário.

        Args:
            user: Instância do usuário a ser atualizada.
        """

        self.session_manager.add(user)
        await self.session.flush()
        await self.session_manager.refresh(user)
    
    async def delete(self, user: User) -> None:
        """
        Deleta um usuário.

        Args:
            user: Instância do usuário a ser deletada.
        """

        await self.session_manager.delete(user)
        await self.session.flush()

    def _apply_filters[T](
        self,
        stmt: Select[tuple[T]],
        filters: PaginationFilters,
    ) -> Select[tuple[T]]:
        """
        Aplica filtros à query.

        Args:
            stmt: Statement SQL base.
            filters: Filtros a aplicar.

        Returns:
            Select: Statement com filtros aplicados.
        """

        if filters.phone is not None:
            stmt = stmt.where(User.phone.like(f"%{filters.phone}%"))
        if filters.email is not None:
            stmt = stmt.where(User.email.ilike(f"%{filters.email}%"))
        if filters.is_admin is not None:
            stmt = stmt.where(User.is_admin == filters.is_admin)
        if filters.is_verified is not None:
            stmt = stmt.where(User.is_verified == filters.is_verified)
        if filters.is_active is not None:
            stmt = stmt.where(User.is_active == filters.is_active)

        return stmt
