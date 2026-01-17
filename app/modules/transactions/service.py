"""Service para lógica de negócio de transações."""

from app.modules.transactions.repository import TransactionRepository
from app.common.base_service import BaseService
from app.modules.transactions.schemas import (
    TransactionCreate,
    TransactionRead,
    TransactionUpdate,
    QueryTransactions,
    PaginatedTransactions,
)
from app.modules.transactions.model import Transaction
from app.modules.users.model import User
from app.core.exceptions import (
    NotFound,
)
from app.utils.bot import is_bot


class TransactionService(BaseService):
    """Service para operações de negócio com transações."""

    def __init__(
        self,
        transaction_repo: TransactionRepository,
    ):

        super().__init__(
            repo=transaction_repo,
            schema_model=TransactionRead,
            paginated_model=PaginatedTransactions,
        )

    async def count_user_transactions(
        self,
        user: User,
        filters: QueryTransactions | None = None,
    ) -> int:
        """
        Conta total de transações do usuário.

        Args:
            user: Usuário dono das transações.
            filters: Filtros opcionais.

        Returns:
            int: Total de transações.
        """
        if filters is None:
            filters = QueryTransactions(user_id=user.id)
        else:
            filters.user_id = user.id

        return await self.repo.count(filters)

    async def get(
        self,
        transaction_id: int,
        user: User,
    ) -> Transaction:
        """
        Obtém uma transação específica do usuário.

        Args:
            transaction_id: ID da transação.
            user: Usuário que está buscando.

        Returns:
            Transaction: Transação encontrada.

        Raises:
            NotFound: Se transação não existe.
            PermissionDenied: Se transação não pertence ao usuário.
        """

        transaction = await self.repo.get_by_id(transaction_id)

        if not is_bot(user) and transaction.user_id != user.id:
            # 404, não 403, para não vazar existência da transação
            raise NotFound("This transaction does not belong to you")

        return transaction

    async def create(
        self,
        transaction_create: TransactionCreate,
    ) -> TransactionRead:

        return await self.repo.create_from_schema(schema=transaction_create)

    async def update(
        self,
        transaction_id: int,
        data: TransactionUpdate,
        user: User,
    ) -> Transaction:
        """
        Atualiza uma transação existente.

        Args:
            transaction_id: ID da transação.
            data: Novos dados.
            user: Usuário que está atualizando.

        Returns:
            Transaction: Transação atualizada.

        Raises:
            NotFound: Se transação não existe.
            PermissionDenied: Se transação não pertence ao usuário.
            ValidationError: Se dados inválidos.
        """

        transaction = await self.get(transaction_id, user)

        return await self.repo.update_from_schema(
            obj=transaction,
            schema=data,
        )

    async def delete(
        self,
        transaction_id: int,
        user: User,
    ) -> None:
        """
        Deleta uma transação.

        Args:
            transaction_id: ID da transação.
            user: Usuário que está deletando.

        Raises:
            NotFound: Se transação não existe.
            PermissionDenied: Se transação não pertence ao usuário.
        """

        transaction = await self.get(transaction_id, user)
        await self.repo.delete(obj=transaction)
