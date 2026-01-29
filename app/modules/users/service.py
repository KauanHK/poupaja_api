"""Service para lógica de negócio de usuários."""

from pydantic import TypeAdapter

from app.db.uow import UnitOfWork
from app.db.uow import UnitOfWork
from app.modules.users.repository import UserRepository
from app.modules.users.filters import PaginationFilters
from app.modules.users.model import User
from app.modules.users.schemas import (
    UserRead,
    UserUpdate,
    UserPaginated,
    QueryUsers,
    UserSearchParams,
)

user_read_adapter = TypeAdapter(list[UserRead])


class UserService:
    """Service para operações de negócio com usuários."""

    def __init__(
        self,
        uow: UnitOfWork,
        user_repo: UserRepository,
    ) -> None:

        self.uow = uow
        self.repo = user_repo

    async def paginate(
        self,
        filters: QueryUsers,
        page: int = 1,
        page_size: int = 20,
    ) -> UserPaginated:
        """
        Retorna usuários paginados.

        Args:
            filters: Filtros opcionais.
            page: Número da página.
            page_size: Itens por página.

        Returns:
            UserPaginated: Resultado paginado de usuários.
        """

        user_filters = PaginationFilters(**filters.filters_only())

        total = await self.repo.count(filters=user_filters)
        users = await self.repo.fetch_page(
            filters=user_filters,
            page=page,
            page_size=page_size,
        )

        return UserPaginated(
            items=user_read_adapter.validate_python(users),
            total=total,
            page=page,
            page_size=page_size,
        )

    async def get_by_id(self, user_id: int) -> User:
        """
        Obtém um usuário por ID.

        Args:
            user_id: ID do usuário.

        Returns:
            UserRead: Usuário encontrado.

        Raises:
            NotFound: Se usuário não existe.
        """

        return await self.repo.get_by_id(user_id)

    async def get_by_email(self, email: str) -> User:
        """
        Obtém um usuário por email.

        Args:
            email: Email do usuário.

        Returns:
            UserRead: Usuário encontrado.

        Raises:
            NotFound: Se usuário não existe.
        """

        return await self.repo.get_by_email(email)

    async def get_by_phone(self, phone: str) -> User:
        """
        Obtém um usuário por telefone.

        Args:
            phone: Telefone do usuário.

        Returns:
            UserRead: Usuário encontrado.

        Raises:
            NotFound: Se usuário não existe.
        """

        return await self.repo.get_by_phone(phone)

    async def find(self, search: UserSearchParams) -> User:
        """
        Busca um usuário a partir de parâmetros de busca exclusivos.

        Args:
            search: Parâmetros de busca (email ou phone).

        Returns:
            UserRead: Usuário encontrado.

        Raises:
            ValueError: Se os parâmetros forem inválidos.
        """

        if search.email is not None:
            return await self.repo.get_by_email(search.email)
        elif search.phone is not None:
            return await self.repo.get_by_phone(search.phone)
        raise ValueError("É necessário informar email ou phone para busca.")

    async def update(self, user: User, user_update: UserUpdate) -> User:
        """
        Atualiza dados de um usuário.

        Args:
            user: Usuário a ser atualizado.
            user_update: Dados para atualização.

        Returns:
            User: Usuário atualizado.
        """

        update_data = user_update.model_dump(exclude_unset=True)

        for field, value in update_data.items():
            setattr(user, field, value)

        async with self.uow:
            await self.repo.update(user=user)
        return user

    async def delete(self, user: User) -> None:
        """
        Remove um usuário.

        Args:
            user: Usuário a ser removido.

        Raises:
            NotFound: Se usuário não existe.
        """

        async with self.uow:
            await self.repo.delete(user)

    async def activate(self, user: User) -> User:
        """
        Ativa um usuário.

        Args:
            user: Usuário a ser ativado.

        Returns:
            User: Usuário ativado.
        """

        user.is_active = True
        async with self.uow:
            await self.repo.update(user=user)
        return user

    async def deactivate(self, user: User) -> User:
        """
        Desativa um usuário.

        Args:
            user: Usuário a ser desativado.

        Returns:
            User: Usuário desativado.
        """

        user.is_active = False
        async with self.uow:
            await self.repo.update(user=user)
        return user
