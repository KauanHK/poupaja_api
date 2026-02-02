"""Service para lógica de negócio de transações."""

from pydantic import TypeAdapter

from app.db.uow import UnitOfWork
from app.modules.transactions.repository import TransactionRepository
from app.modules.transactions.schemas import (
    TransactionCreate,
    TransactionRead,
    TransactionUpdate,
    QueryTransactions,
    PaginatedTransactions,
)
from app.modules.transactions.model import Transaction
from app.modules.users.model import User
from app.core.exceptions import NotFound
from app.utils.bot import is_bot

transaction_read_adapter = TypeAdapter(list[TransactionRead])


class TransactionService:
    """Service para operações de negócio com transações."""

    def __init__(
        self,
        uow: UnitOfWork,
        transaction_repo: TransactionRepository,
    ) -> None:

        self.uow = uow
        self.repo = transaction_repo

    async def paginate(
        self,
        page: int,
        page_size: int,
        filters: QueryTransactions,
    ) -> PaginatedTransactions:
        """Retorna transações paginadas.

        Args:
            filters: Filtros obrigatórios (incluindo user_id).
            page: Número da página.
            page_size: Itens por página.

        Returns:
            PaginatedTransactions: Resultado paginado de transações.
        """

        total = await self.repo.count(filters=filters)
        transactions = await self.repo.fetch_page(
            filters=filters,
            page=page,
            page_size=page_size,
        )

        return PaginatedTransactions(
            items=transaction_read_adapter.validate_python(transactions),
            total=total,
            page=page,
            page_size=page_size,
        )

    async def get(
        self,
        transaction_id: int,
    ) -> Transaction:
        """
        Obtém uma transação específica do usuário.

        Args:
            transaction_id: ID da transação.

        Returns:
            Transaction: Transação encontrada.

        Raises:
            NotFound: Se transação não existe.
        """

        return await self.repo.get_by_id(transaction_id)
    
    async def get_user_transaction(
        self,
        user_id: int,
        transaction_id: int,
    ) -> Transaction:
        """
        Obtém uma transação específica de um usuário pelo ID do usuário.

        Args:
            transaction_id: ID da transação.
            user_id: ID do usuário dono da transação.

        Returns:
            Transaction: Transação encontrada.

        Raises:
            NotFound: Se transação não existe ou não pertence ao usuário.
        """

        transaction = await self.repo.get_by_id(transaction_id)

        if transaction.user_id != user_id:
            # 404, não 403, para não vazar existência da transação
            raise NotFound("Transação não encontrada.")

        return transaction
    
    async def create(
        self,
        transaction_create: TransactionCreate,
    ) -> Transaction:
        """Cria uma nova transação.

        Args:
            transaction_create: Dados da transação.

        Returns:
            Transaction: Transação criada.
        """

        async with self.uow:
            return await self.repo.create(transaction_create)

    async def update(
        self,
        transaction_id: int,
        data: TransactionUpdate,
        user: User,
    ) -> Transaction:
        """Atualiza uma transação existente.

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

        print(1)
        transaction = await self.get_user_transaction(
            transaction_id=transaction_id,
            user_id=user.id,
        )
        print(2)
        update_data = data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(transaction, field, value)

        async with self.uow:
            await self.repo.update(transaction=transaction)
        return transaction

    async def delete(
        self,
        transaction_id: int,
        user: User,
    ) -> None:
        """Deleta uma transação.

        Args:
            transaction_id: ID da transação.
            user: Usuário que está deletando.

        Raises:
            NotFound: Se transação não existe.
            PermissionDenied: Se transação não pertence ao usuário.
        """

        transaction = await self.get_user_transaction(transaction_id, user.id)
        async with self.uow:
            await self.repo.delete(transaction)
    
    async def delete_user_transaction(
        self,
        transaction_id: int,
        user_id: int,
    ) -> None:
        """Deleta uma transação de um usuário pelo ID do usuário.

        Args:
            transaction_id: ID da transação.
            user_id: ID do usuário dono da transação.

        Raises:
            NotFound: Se transação não existe ou não pertence ao usuário.
        """

        transaction = await self.get_user_transaction(
            transaction_id=transaction_id,
            user_id=user_id,
        )
        async with self.uow:
            await self.repo.delete(transaction)
