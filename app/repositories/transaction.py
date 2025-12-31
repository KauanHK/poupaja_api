from typing import Sequence
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import case, select, Select, func
from sqlalchemy.orm import joinedload

from app.repositories.base import BaseRepository
from app.models.transactions import Transaction
from app.schemas.transactions import TransactionCreate, QueryTransactions
from app.core.exceptions import NotFound


class TransactionRepository(BaseRepository[Transaction]):
    """Repository para operações com transações."""

    def __init__(self, db: AsyncSession) -> None:
        super().__init__(db, Transaction)

    async def get_list(
        self,
        filters: QueryTransactions,
        limit: int | None = None,
        offset: int = 0,
    ) -> Sequence[Transaction]:
        """
        Obtém lista de transações com filtros, paginação e eager loading.

        Args:
            filters: Filtros para aplicar na consulta.
            limit: Número máximo de registros (None = sem limite).
            offset: Número de registros a pular.

        Returns:
            Sequence[Transaction]: Lista de transações encontradas.
        """

        base_stmt = (
            select(Transaction)
            .options(joinedload(Transaction.category))
            .order_by(Transaction.transaction_date.desc())
        )

        stmt = self._apply_filters(base_stmt, filters)

        if limit is not None:
            stmt = stmt.limit(limit)
        if offset > 0:
            stmt = stmt.offset(offset)

        result = await self.db.execute(stmt)
        return result.unique().scalars().all()

    async def count(self, filters: QueryTransactions) -> int:
        """
        Conta o total de transações que correspondem aos filtros.

        Args:
            filters: Filtros para aplicar na contagem.

        Returns:
            int: Número total de transações.
        """

        base_stmt = select(func.count(Transaction.id))
        stmt = self._apply_filters(base_stmt, filters)

        result = await self.db.execute(stmt)
        return result.scalar() or 0

    async def get_by_id(
        self,
        transaction_id: int,
        load_relations: bool = True,
    ) -> Transaction:
        """
        Obtém uma transação específica por ID.

        Args:
            transaction_id: ID da transação a ser obtida.
            load_relations: Se True, carrega relacionamentos (category).

        Returns:
            Transaction: Transação encontrada.

        Raises:
            NotFound: Se a transação não for encontrada.
        """

        stmt = select(Transaction).where(Transaction.id == transaction_id)

        if load_relations:
            stmt = stmt.options(joinedload(Transaction.category))

        result = await self.db.execute(stmt)
        transaction = result.unique().scalars().first()

        if transaction is None:
            raise NotFound(f"Transaction with id {transaction_id} not found")

        return transaction

    async def get_by_user(
        self,
        user_id: int,
        limit: int = 10,
    ) -> Sequence[Transaction]:
        """
        Obtém as últimas transações de um usuário específico.

        Args:
            user_id: ID do usuário.
            limit: Número máximo de transações a retornar.

        Returns:
            Sequence[Transaction]: Lista de transações do usuário.
        """

        filters = QueryTransactions(user_id=user_id)
        return await self.get_list(filters, limit=limit)

    async def update(
        self,
        transaction: Transaction
    ) -> Transaction:
        """
        Atualiza uma transação existente.

        Args:
            transaction: Transação com dados atualizados.

        Returns:
            Transaction: Transação atualizada.
        """

        return await super().update(transaction)

    async def delete_by_id(self, transaction_id: int) -> None:
        """
        Deleta uma transação específica por ID.

        Args:
            transaction_id: ID da transação a ser deletada.

        Raises:
            NotFound: Se a transação não for encontrada.
        """

        transaction = await self.get_by_id(transaction_id, load_relations=False)
        await self.db.delete(transaction)
        await self.db.commit()

    async def get_user_summary(
        self,
        user_id: int,
        start_date: str | None = None,
        end_date: str | None = None,
    ) -> dict:
        """
        Calcula resumo financeiro de um usuário.

        Args:
            user_id: ID do usuário.
            start_date: Data inicial para filtro.
            end_date: Data final para filtro.

        Returns:
            dict: Resumo com total de receitas, despesas e saldo.
        """

        stmt = select(
            func.sum(
                case(
                    (Transaction.type == "income", Transaction.amount),
                    else_=0
                )
            ).label("total_income"),
            func.sum(
                case(
                    (Transaction.type == "expense", Transaction.amount),
                    else_=0
                )
            ).label("total_expense"),
        ).where(Transaction.user_id == user_id)

        if start_date:
            stmt = stmt.where(Transaction.transaction_date >= start_date)
        if end_date:
            stmt = stmt.where(Transaction.transaction_date <= end_date)

        result = await self.db.execute(stmt)
        row = result.first()

        total_income = float(row.total_income or 0)
        total_expense = float(row.total_expense or 0)

        return {
            "total_income": total_income,
            "total_expense": total_expense,
            "balance": total_income - total_expense,
        }

    def _apply_filters(
        self,
        base_stmt: Select,
        filters: QueryTransactions,
    ) -> Select:
        """
        Aplica filtros a uma declaração SELECT.

        Args:
            base_stmt: Declaração SQL base.
            filters: Filtros a serem aplicados.

        Returns:
            Select: Declaração SQL com filtros aplicados.
        """

        if filters.user_id is not None:
            base_stmt = base_stmt.where(Transaction.user_id == filters.user_id)

        if filters.start_date is not None:
            base_stmt = base_stmt.where(
                Transaction.transaction_date >= filters.start_date
            )

        if filters.end_date is not None:
            base_stmt = base_stmt.where(
                Transaction.transaction_date <= filters.end_date
            )

        if filters.min_amount is not None:
            base_stmt = base_stmt.where(Transaction.amount >= filters.min_amount)

        if filters.max_amount is not None:
            base_stmt = base_stmt.where(Transaction.amount <= filters.max_amount)

        if filters.description_contains is not None:
            base_stmt = base_stmt.where(
                Transaction.description.ilike(f"%{filters.description_contains}%")
            )

        if filters.transaction_type is not None:
            base_stmt = base_stmt.where(Transaction.type == filters.transaction_type)

        if filters.category_id is not None:
            base_stmt = base_stmt.where(
                Transaction.category_id == filters.category_id
            )

        return base_stmt
