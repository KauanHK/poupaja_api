from typing import Sequence
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import case, select, Select, func
from sqlalchemy.orm import selectinload

from app.repositories.base import BaseRepository
from app.models.transactions import Transaction
from app.schemas.transactions import QueryTransactions


class TransactionRepository(BaseRepository[Transaction]):
    """Repository para operações com transações."""

    def __init__(self, db: AsyncSession) -> None:
        super().__init__(db, Transaction)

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

    def get_select(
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

        base_stmt = base_stmt.options(selectinload(Transaction.category))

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
