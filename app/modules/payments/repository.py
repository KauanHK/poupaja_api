"""Repository para operações com pagamentos."""

from typing import Sequence

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, Select, func

from app.common.base_repository import BaseRepository
from app.modules.payments.model import Payment
from app.modules.payments.schemas import QueryPayments
from app.core.exceptions import NotFound


class PaymentRepository(BaseRepository[Payment]):
    """Repository para operações com pagamentos."""

    def __init__(self, db: AsyncSession) -> None:
        super().__init__(db, Payment)

    async def get_list(
        self,
        filters: QueryPayments | None = None,
        limit: int | None = None,
        offset: int = 0,
    ) -> Sequence[Payment]:
        """
        Obtém lista de pagamentos com filtros e paginação.

        Args:
            filters: Filtros para aplicar na consulta.
            limit: Número máximo de registros.
            offset: Número de registros a pular.

        Returns:
            Sequence[Payment]: Lista de pagamentos.
        """

        base_stmt = select(Payment).order_by(Payment.created_at.desc())

        if filters:
            if filters.user_id:
                base_stmt = base_stmt.where(Payment.user_id == filters.user_id)
            if filters.status:
                base_stmt = base_stmt.where(Payment.status == filters.status)
            if filters.reminded is not None:
                if filters.reminded:
                    base_stmt = base_stmt.where(Payment.reminded_at.is_not(None))
                else:
                    base_stmt = base_stmt.where(Payment.reminded_at.is_(None))

        if limit is not None:
            base_stmt = base_stmt.limit(limit)
        if offset > 0:
            base_stmt = base_stmt.offset(offset)

        result = await self.db.execute(base_stmt)
        return result.scalars().all()

    async def get_by_id(self, payment_id: int) -> Payment:
        """
        Obtém um pagamento por ID.

        Args:
            payment_id: ID do pagamento.

        Returns:
            Payment: Pagamento encontrado.

        Raises:
            NotFound: Se pagamento não existe.
        """

        payment = await self.db.get(Payment, payment_id)
        if payment is None:
            raise NotFound(f"Payment with id {payment_id} not found")
        return payment

    async def get_by_user_id(
        self,
        user_id: int,
        limit: int | None = None,
    ) -> Sequence[Payment]:
        """
        Busca pagamentos por ID de usuário.

        Args:
            user_id: ID do usuário.
            limit: Número máximo de registros.

        Returns:
            Sequence[Payment]: Lista de pagamentos do usuário.
        """
        stmt = (
            select(Payment)
            .where(Payment.user_id == user_id)
            .order_by(Payment.created_at.desc())
        )

        if limit:
            stmt = stmt.limit(limit)

        result = await self.db.execute(stmt)
        return result.scalars().all()

    async def count(self, filters: QueryPayments | None = None) -> int:
        """
        Conta total de pagamentos com filtros opcionais.

        Args:
            filters: Filtros para aplicar na contagem.

        Returns:
            int: Total de pagamentos.
        """

        stmt = select(func.count(Payment.id))

        if filters:
            stmt = self.get_select(stmt, filters)

        result = await self.db.execute(stmt)
        return result.scalar() or 0

    def get_select(
        self,
        base_stmt: Select,
        filters: QueryPayments,
    ) -> Select:
        """
        Aplica filtros à query.

        Args:
            base_stmt: Statement SQL base.
            filters: Filtros a aplicar.

        Returns:
            Select: Statement com filtros aplicados.
        """
        if filters.user_id is not None:
            base_stmt = base_stmt.where(Payment.user_id == filters.user_id)

        if filters.status is not None:
            base_stmt = base_stmt.where(Payment.status == filters.status)

        return base_stmt
