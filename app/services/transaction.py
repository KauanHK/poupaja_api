"""Service para lógica de negócio de transações."""

from datetime import datetime
from typing import Sequence

from app.repositories.transaction import TransactionRepository
from app.schemas.transactions import (
    TransactionCreate,
    TransactionUpdate,
    QueryTransactions,
    TransactionSummary,
)
from app.models.transactions import Transaction
from app.models.user import User
from app.core.exceptions import (
    NotFound,
    PermissionDenied,
    ValidationError,
)


class TransactionService:
    """Service para operações de negócio com transações."""

    def __init__(
        self,
        transaction_repo: TransactionRepository,
    ):
        self.transaction_repo = transaction_repo

    async def create_transaction(
        self,
        data: TransactionCreate,
        user: User,
    ) -> Transaction:
        """
        Cria uma nova transação com validações de negócio.

        Args:
            data: Dados da transação.
            user: Usuário que está criando a transação.

        Returns:
            Transaction: Transação criada.

        Raises:
            ValidationError: Se dados inválidos.
            NotFound: Se categoria não existe.
            PermissionDenied: Se usuário não tem permissão.
        """
        # Validação 1: Amount deve ser positivo
        if data.amount <= 0:
            raise ValidationError("Amount must be positive")

        # Validação 2: Categoria existe e pertence ao usuário (se não for pública)
        if data.category_id:
            category = await self.category_repo.get_by_id(data.category_id)
            if not category:
                raise NotFound(f"Category {data.category_id} not found")
            
            # Se categoria tem user_id, deve ser do usuário atual
            if hasattr(category, 'user_id') and category.user_id:
                if category.user_id != user.id:
                    raise PermissionDenied("Cannot use another user's category")

        # Validação 3: Data não pode ser no futuro (opcional, depende da regra)
        if data.transaction_date and data.transaction_date > datetime.now():
            raise ValidationError("Transaction date cannot be in the future")

        # Cria a transação
        return await self.transaction_repo.create_from_schema(
            data,
            user_id=user.id,
        )

    async def get_user_transactions(
        self,
        user: User,
        filters: QueryTransactions | None = None,
        limit: int = 100,
        offset: int = 0,
    ) -> Sequence[Transaction]:
        """
        Lista transações do usuário com filtros e paginação.

        Args:
            user: Usuário dono das transações.
            filters: Filtros opcionais.
            limit: Máximo de registros.
            offset: Número de registros a pular.

        Returns:
            Sequence[Transaction]: Lista de transações.
        """

        if filters is None:
            filters = QueryTransactions(user_id=user.id)
        else:
            filters.user_id = user.id

        return await self.transaction_repo.get_list(
            filters=filters,
            limit=limit,
            offset=offset,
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

        return await self.transaction_repo.count(filters)

    async def get_transaction(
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
        transaction = await self.transaction_repo.get_by_id(transaction_id)

        # Valida propriedade
        if transaction.user_id != user.id:
            raise PermissionDenied("This transaction does not belong to you")

        return transaction

    async def update_transaction(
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
        # Busca e valida propriedade
        transaction = await self.get_transaction(transaction_id, user)

        # Validações de negócio
        if data.amount is not None and data.amount <= 0:
            raise ValidationError("Amount must be positive")

        if data.category_id is not None:
            category = await self.category_repo.get_by_id(data.category_id)
            if not category:
                raise NotFound(f"Category {data.category_id} not found")

        if data.transaction_date and data.transaction_date > datetime.now():
            raise ValidationError("Transaction date cannot be in the future")

        # Atualiza usando método genérico (apenas campos fornecidos)
        return await self.transaction_repo.update_from_schema(
            transaction,
            data,
            exclude_unset=True,
        )

    async def delete_transaction(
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
        # Busca e valida propriedade
        transaction = await self.get_transaction(transaction_id, user)

        # Deleta
        await self.transaction_repo.delete_by_id(transaction_id)

    async def get_user_summary(
        self,
        user: User,
        start_date: datetime | None = None,
        end_date: datetime | None = None,
    ) -> TransactionSummary:
        """
        Calcula resumo financeiro do usuário.

        Args:
            user: Usuário.
            start_date: Data inicial (opcional).
            end_date: Data final (opcional).

        Returns:
            TransactionSummary: Resumo com receitas, despesas e saldo.
        """
        summary = await self.transaction_repo.get_user_summary(
            user_id=user.id,
            start_date=str(start_date) if start_date else None,
            end_date=str(end_date) if end_date else None,
        )

        return TransactionSummary(**summary)

    async def get_monthly_summary(
        self,
        user: User,
        year: int | None = None,
        month: int | None = None,
    ) -> TransactionSummary:
        """
        Calcula resumo financeiro de um mês específico.

        Args:
            user: Usuário.
            year: Ano (padrão: ano atual).
            month: Mês (padrão: mês atual).

        Returns:
            TransactionSummary: Resumo do mês.
        """
        now = datetime.now()
        year = year or now.year
        month = month or now.month

        # Primeiro e último dia do mês
        from calendar import monthrange
        start_date = datetime(year, month, 1)
        last_day = monthrange(year, month)[1]
        end_date = datetime(year, month, last_day, 23, 59, 59)

        return await self.get_user_summary(user, start_date, end_date)

    async def get_recent_transactions(
        self,
        user: User,
        limit: int = 10,
    ) -> Sequence[Transaction]:
        """
        Obtém as transações mais recentes do usuário.

        Args:
            user: Usuário.
            limit: Número de transações (padrão: 10).

        Returns:
            Sequence[Transaction]: Transações recentes.
        """
        return await self.transaction_repo.get_by_user(
            user_id=user.id,
            limit=limit,
        )

    async def bulk_create_transactions(
        self,
        transactions_data: list[TransactionCreate],
        user: User,
    ) -> list[Transaction]:
        """
        Cria múltiplas transações de uma vez (ex: import CSV).

        Args:
            transactions_data: Lista de transações a criar.
            user: Usuário dono das transações.

        Returns:
            list[Transaction]: Transações criadas.

        Raises:
            ValidationError: Se alguma transação for inválida.
        """
        # Validações em lote
        for data in transactions_data:
            if data.amount <= 0:
                raise ValidationError(
                    f"Invalid amount in transaction: {data.description}"
                )

        # Cria todas de uma vez (bulk insert - 1 query!)
        return await self.transaction_repo.create_many_from_schemas(
            transactions_data,
            user_id=user.id,
        )

    async def get_transactions_by_category(
        self,
        user: User,
        category_id: int,
        limit: int = 50,
    ) -> Sequence[Transaction]:
        """
        Lista transações de uma categoria específica.

        Args:
            user: Usuário.
            category_id: ID da categoria.
            limit: Máximo de transações.

        Returns:
            Sequence[Transaction]: Transações da categoria.
        """
        filters = QueryTransactions(
            user_id=user.id,
            category_id=category_id,
        )

        return await self.transaction_repo.get_list(
            filters=filters,
            limit=limit,
        )

    async def search_transactions(
        self,
        user: User,
        search_term: str,
        limit: int = 50,
    ) -> Sequence[Transaction]:
        """
        Busca transações por termo na descrição.

        Args:
            user: Usuário.
            search_term: Termo a buscar.
            limit: Máximo de resultados.

        Returns:
            Sequence[Transaction]: Transações encontradas.
        """
        filters = QueryTransactions(
            user_id=user.id,
            description_contains=search_term,
        )

        return await self.transaction_repo.get_list(
            filters=filters,
            limit=limit,
        )