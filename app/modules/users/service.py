"""Service para lógica de negócio de usuários."""

from app.modules.users.repository import UserRepository
from app.modules.users.filters import UserFilters
from app.modules.users.model import User
from app.modules.users.schemas import (
    UserRead,
    UserUpdate,
    UserPaginated,
    QueryUsers,
    UserSearchParams,
)


class UserService:
    """Service para operações de negócio com usuários."""

    def __init__(self, user_repo: UserRepository) -> None:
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

        user_filters = UserFilters(**filters.filters_only())

        total = await self.repo.count(filters=user_filters)
        users = await self.repo.fetch_page(
            filters=user_filters,
            page=page,
            page_size=page_size,
        )

        return UserPaginated(
            items=[UserRead.model_validate(user) for user in users],
            total=total,
            page=page,
            page_size=page_size,
        )

    async def get_by_id(self, user_id: int) -> UserRead:
        """
        Obtém um usuário por ID.

        Args:
            user_id: ID do usuário.

        Returns:
            UserRead: Usuário encontrado.

        Raises:
            NotFound: Se usuário não existe.
        """

        user = await self.repo.get_by_id(user_id)
        return UserRead.model_validate(user)

    async def find(self, search: UserSearchParams) -> UserRead:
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
            user = await self.repo.get_by_email(search.email)
        elif search.phone is not None:
            user = await self.repo.get_by_phone(search.phone)
        else:
            raise ValueError("É necessário informar email ou phone para busca.")

        return UserRead.model_validate(user)

    async def update(self, user: User, user_update: UserUpdate) -> UserRead:
        """
        Atualiza dados de um usuário.

        Args:
            user: Usuário a ser atualizado.
            user_update: Dados para atualização.

        Returns:
            UserRead: Usuário atualizado.
        """

        update_data = user_update.model_dump(exclude_unset=True)

        for field, value in update_data.items():
            setattr(user, field, value)

        updated_user = await self.repo.update(user=user)
        return UserRead.model_validate(updated_user)

    async def delete(self, user: User) -> None:
        """
        Remove um usuário.

        Args:
            user: Usuário a ser removido.

        Raises:
            NotFound: Se usuário não existe.
        """

        await self.repo.delete(user)
