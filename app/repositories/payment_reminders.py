"""Repository para operações com lembretes de pagamento."""

from typing import Sequence

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, Select, func

from app.repositories.base import BaseRepository
from app.models.cakto.payment_reminders import PaymentReminder
from app.schemas.payment_reminders import QueryPaymentReminders
from app.core.exceptions import NotFound


class PaymentReminderRepository(BaseRepository[PaymentReminder]):
    """Repository para operações com lembretes de pagamento."""

    def __init__(self, db: AsyncSession) -> None:
        super().__init__(db, PaymentReminder)

    async def get_list(
        self,
        filters: QueryPaymentReminders | None = None,
        limit: int | None = None,
        offset: int = 0,
    ) -> Sequence[PaymentReminder]:
        """
        Obtém lista de lembretes com filtros e paginação.

        Args:
            filters: Filtros para aplicar na consulta.
            limit: Número máximo de registros.
            offset: Número de registros a pular.

        Returns:
            Sequence[PaymentReminder]: Lista de lembretes.
        """

        base_stmt = select(PaymentReminder).order_by(PaymentReminder.sent_at.desc())

        if filters:
            if filters.payment_id:
                base_stmt = base_stmt.where(
                    PaymentReminder.payment_id == filters.payment_id
                )
            if filters.success is not None:
                base_stmt = base_stmt.where(PaymentReminder.success == filters.success)

        if limit is not None:
            base_stmt = base_stmt.limit(limit)
        if offset > 0:
            base_stmt = base_stmt.offset(offset)

        result = await self.db.execute(base_stmt)
        return result.scalars().all()

    async def get_by_id(self, reminder_id: int) -> PaymentReminder:
        """
        Obtém um lembrete por ID.

        Args:
            reminder_id: ID do lembrete.

        Returns:
            PaymentReminder: Lembrete encontrado.

        Raises:
            NotFound: Se lembrete não existe.
        """

        reminder = await self.db.get(PaymentReminder, reminder_id)
        if reminder is None:
            raise NotFound(f"PaymentReminder with id {reminder_id} not found")
        return reminder

    async def get_by_payment_id(
        self,
        payment_id: int,
        limit: int | None = None,
    ) -> Sequence[PaymentReminder]:
        """
        Busca lembretes por ID de pagamento.

        Args:
            payment_id: ID do pagamento.
            limit: Número máximo de registros.

        Returns:
            Sequence[PaymentReminder]: Lista de lembretes do pagamento.
        """
        stmt = (
            select(PaymentReminder)
            .where(PaymentReminder.payment_id == payment_id)
            .order_by(PaymentReminder.sent_at.desc())
        )

        if limit:
            stmt = stmt.limit(limit)

        result = await self.db.execute(stmt)
        return result.scalars().all()

    async def count(self, filters: QueryPaymentReminders | None = None) -> int:
        """
        Conta total de lembretes com filtros opcionais.

        Args:
            filters: Filtros para aplicar na contagem.

        Returns:
            int: Total de lembretes.
        """

        stmt = select(func.count(PaymentReminder.id))

        if filters:
            stmt = self.get_select(stmt, filters)

        result = await self.db.execute(stmt)
        return result.scalar() or 0

    def get_select(
        self,
        base_stmt: Select,
        filters: QueryPaymentReminders,
    ) -> Select:
        """
        Aplica filtros à query.

        Args:
            base_stmt: Statement SQL base.
            filters: Filtros a aplicar.

        Returns:
            Select: Statement com filtros aplicados.
        """

        if filters.payment_id is not None:
            base_stmt = base_stmt.where(
                PaymentReminder.payment_id == filters.payment_id
            )

        if filters.success is not None:
            base_stmt = base_stmt.where(PaymentReminder.success == filters.success)

        return base_stmt
