"""Repository para ScheduledPayment."""

from sqlite3 import IntegrityError
from sqlalchemy import Select, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import IntegrityError
from app.common.paginator import Paginator
from app.db.session_manager import SessionManager
from app.modules.scheduled_payments.model import ScheduledPayment
from app.modules.scheduled_payments.schemas import (
    QueryScheduledPayments,
    ScheduledPaymentCreate,
)


class ScheduledPaymentRepository:
    """Repository para operações com pagamentos agendados."""

    def __init__(self, session: AsyncSession) -> None:
        self.session_manager = SessionManager[ScheduledPayment](session)
        self.paginator = Paginator[ScheduledPayment](session=session)

    async def fetch_page(
        self,
        page: int,
        page_size: int,
        filters: QueryScheduledPayments | None = None,
    ) -> list[ScheduledPayment]:
        """Busca uma página de pagamentos agendados."""

        stmt = select(ScheduledPayment).order_by(ScheduledPayment.due_date.desc())
        if filters:
            stmt = self._apply_filters(stmt, filters)

        return await self.paginator.fetch_page(
            stmt=stmt,
            page=page,
            page_size=page_size,
        )

    async def count(self, filters: QueryScheduledPayments | None = None) -> int:
        """Conta o total de pagamentos agendados aplicando filtros opcionais."""

        stmt = select(ScheduledPayment)
        if filters:
            stmt = self._apply_filters(stmt, filters)
        return await self.paginator.count(stmt=stmt)

    async def get_by_id(self, sp_id: int) -> ScheduledPayment:
        """Obtém um pagamento agendado pelo ID."""

        stmt = select(ScheduledPayment).where(ScheduledPayment.id == sp_id)
        return await self.session_manager.scalar_one(stmt)

    async def get_by_user_and_id(self, user_id: int, sp_id: int) -> ScheduledPayment:
        """Obtém um pagamento agendado pelo usuário e ID."""

        stmt = select(ScheduledPayment).where(
            ScheduledPayment.user_id == user_id,
            ScheduledPayment.id == sp_id,
        )
        return await self.session_manager.scalar_one(stmt)

    async def create(self, sp_in: ScheduledPaymentCreate) -> ScheduledPayment:
        """Cria um novo pagamento agendado."""

        scheduled_payment = ScheduledPayment(**sp_in.model_dump())

        self.session_manager.add(scheduled_payment)
        try:
            await self.session_manager.flush()
        except IntegrityError:
            raise

        return scheduled_payment

    async def update(self, sp: ScheduledPayment, **fields) -> ScheduledPayment:
        """Atualiza campos fornecidos em um pagamento agendado."""

        for field, value in fields.items():
            if value is not None:
                setattr(sp, field, value)

        self.session_manager.add(sp)
        try:
            await self.session_manager.flush()
        except Exception:
            raise
        await self.session_manager.refresh(sp)
        return sp

    async def delete(self, sp: ScheduledPayment) -> None:
        """Deleta um pagamento agendado."""

        await self.session_manager.delete(sp)
        await self.session_manager.flush()

    def _apply_filters(
        self,
        stmt: Select[tuple[ScheduledPayment, ...]],
        filters: QueryScheduledPayments,
    ) -> Select[tuple[ScheduledPayment, ...]]:
        """Aplica filtros ao statement base."""

        conditions = []

        if filters.user_id is not None:
            conditions.append(ScheduledPayment.user_id == filters.user_id)

        if filters.start_date is not None:
            conditions.append(ScheduledPayment.due_date >= filters.start_date)

        if filters.end_date is not None:
            conditions.append(ScheduledPayment.due_date <= filters.end_date)

        if filters.min_amount is not None:
            conditions.append(ScheduledPayment.amount >= filters.min_amount)

        if filters.max_amount is not None:
            conditions.append(ScheduledPayment.amount <= filters.max_amount)

        if filters.description_contains is not None:
            conditions.append(
                ScheduledPayment.description.ilike(
                    f"%{filters.description_contains}%"
                )
            )

        if not conditions:
            return stmt

        return stmt.where(*conditions)
