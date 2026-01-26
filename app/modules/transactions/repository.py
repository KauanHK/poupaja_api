from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import case, select, Select, func
from sqlalchemy.orm import selectinload
from sqlalchemy.exc import NoResultFound

from app.common.session_manager import SessionManager
from app.common.paginator import Paginator
from app.core.exceptions import NotFound
from app.modules.transactions.model import Transaction
from app.modules.transactions.schemas import TransactionCreate, QueryTransactions


class TransactionRepository:
    """Repository para operações com transações."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.session_manager = SessionManager[Transaction](session)
        self.paginator = Paginator[Transaction](session=session)
    
    async def fetch_page(
        self,
        page: int,
        page_size: int,
        filters: QueryTransactions | None = None,
    ) -> list[Transaction]:
        """Busca uma página de transações com base nos filtros fornecidos.

        Args:
            page: Número da página.
            page_size: Itens por página.
            filters: Filtros para a busca.

        Returns:
            list[Transaction]: Página de transações encontradas.
        """

        stmt = select(Transaction).options(selectinload(Transaction.category))
        if filters is not None:
            stmt = self._apply_filters(stmt, filters)

        return await self.paginator.fetch_page(
            stmt=stmt,
            page=page,
            page_size=page_size,
        )
    
    async def count(
        self,
        filters: QueryTransactions | None = None,
    ) -> int:
        """Conta o número de transações com base nos filtros fornecidos.

        Args:
            filters: Filtros para a contagem.

        Returns:
            int: Número de transações encontradas.
        """

        stmt = select(Transaction)
        if filters is not None:
            stmt = self._apply_filters(stmt, filters)
        return await self.paginator.count(stmt=stmt)
    
    async def get_by_id(
        self,
        transaction_id: int,
    ) -> Transaction:
        """Busca uma transação pelo ID.

        Args:
            transaction_id: ID da transação.

        Returns:
            Transaction: Transação encontrada.

        Raises:
            NotFound: Se transação não encontrada.
        """

        stmt = (
            select(Transaction)
            .where(Transaction.id == transaction_id)
            .options(selectinload(Transaction.category))
        )
        try:
            return await self.session_manager.scalar_one(stmt)
        except NoResultFound as exc:
            raise NotFound("Transação não encontrada.") from exc

    async def create(
        self,
        transaction_create: TransactionCreate,
    ) -> Transaction:
        """Cria uma nova transação.

        Args:
            transaction_create: Dados para criação da transação.

        Returns:
            Transaction: Transação criada.
        """

        transaction = Transaction(**transaction_create.model_dump())
        self.session_manager.add(transaction)
        await self.session_manager.flush()
        await self.session_manager.refresh(transaction)
        return transaction

    async def update(self, transaction: Transaction) -> None:
        """Atualiza os dados de uma transação.

        Args:
            transaction: Instância da transação a ser atualizada.
        """

        self.session_manager.add(transaction)
        await self.session.flush()
        await self.session_manager.refresh(transaction)
    
    async def delete(self, transaction: Transaction) -> None:
        """Deleta uma transação.

        Args:
            transaction: Instância da transação a ser deletada.
        """

        await self.session_manager.delete(transaction)
        await self.session_manager.flush()

    def _apply_filters(
        self,
        stmt: Select,
        filters: QueryTransactions,
    ) -> Select:
        """Aplica filtros à query.

        Args:
            stmt: Statement SQL base.
            filters: Filtros a aplicar.

        Returns:
            Select: Statement com filtros aplicados.
        """

        if filters.user_id is not None:
            stmt = stmt.where(Transaction.user_id == filters.user_id)

        if filters.start_date is not None:
            stmt = stmt.where(
                Transaction.transaction_date >= filters.start_date
            )

        if filters.end_date is not None:
            stmt = stmt.where(
                Transaction.transaction_date <= filters.end_date
            )

        if filters.min_amount is not None:
            stmt = stmt.where(Transaction.amount >= filters.min_amount)

        if filters.max_amount is not None:
            stmt = stmt.where(Transaction.amount <= filters.max_amount)

        if filters.description_contains is not None:
            stmt = stmt.where(
                Transaction.description.ilike(f"%{filters.description_contains}%")
            )

        if filters.transaction_type is not None:
            stmt = stmt.where(Transaction.type == filters.transaction_type)

        if filters.category_id is not None:
            stmt = stmt.where(Transaction.category_id == filters.category_id)

        return stmt
