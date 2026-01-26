"""Repository para ScheduledPayment."""

from decimal import Decimal

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.common.paginator import Paginator
from app.common.session_manager import SessionManager
from app.core.exceptions import NotFound
from app.modules.scheduled_payments.model import ScheduledPayment
from app.modules.scheduled_payments.schemas import QueryScheduledPayments


class ScheduledPaymentRepository:
    """Repository para operações com pagamentos agendados."""

    def __init__(
        self,
        session_manager: SessionManager[ScheduledPayment],
        paginator: Paginator[ScheduledPayment],
    ):
        self.session_manager = session_manager
        self.paginator = paginator

    async def fetch_page(
        self,
        skip: int = 0,
        limit: int = 10,
        filters: QueryScheduledPayments | None = None,
    ):
        """
        Busca uma página de pagamentos agendados.

        Args:
            skip: Número de registros a pular.
            limit: Número máximo de registros a retornar.
            filters: Filtros a aplicar.

        Returns:
            PaginatedResponse com os pagamentos agendados.
        """
        base_stmt = select(ScheduledPayment).order_by(ScheduledPayment.due_date.desc())

        if filters:
            base_stmt = self._apply_filters(base_stmt, filters)

        return await self.paginator.paginate(
            statement=base_stmt,
            skip=skip,
            limit=limit,
        )

    async def count(self, filters: QueryScheduledPayments | None = None) -> int:
        """
        Conta o total de pagamentos agendados.

        Args:
            filters: Filtros a aplicar.

        Returns:
            Total de pagamentos agendados.
        """
        stmt = select(func.count(ScheduledPayment.id))

        if filters:
            base_stmt = select(ScheduledPayment)
            base_stmt = self._apply_filters(base_stmt, filters)
            stmt = select(func.count()).select_from(base_stmt.subquery())

        async with self.session_manager.get_session() as session:
            result = await session.execute(stmt)
            return result.scalar() or 0

    async def get_by_id(self, sp_id: int) -> ScheduledPayment:
        """
        Obtém um pagamento agendado pelo ID.

        Args:
            sp_id: ID do pagamento agendado.

        Returns:
            ScheduledPayment encontrado.

        Raises:
            NotFound: Se o pagamento agendado não for encontrado.
        """
        stmt = select(ScheduledPayment).where(ScheduledPayment.id == sp_id)

        async with self.session_manager.get_session() as session:
            result = await session.execute(stmt)
            sp = result.scalars().first()

        if not sp:
            raise NotFound("Pagamento agendado não encontrado.")

        return sp

    async def get_by_user_and_id(
        self, user_id: int, sp_id: int
    ) -> ScheduledPayment:
        """
        Obtém um pagamento agendado pelo ID do usuário e ID do pagamento.

        Args:
            user_id: ID do usuário.
            sp_id: ID do pagamento agendado.

        Returns:
            ScheduledPayment encontrado.

        Raises:
            NotFound: Se o pagamento agendado não for encontrado.
        """
        stmt = select(ScheduledPayment).where(
            ScheduledPayment.user_id == user_id, ScheduledPayment.id == sp_id
        )

        async with self.session_manager.get_session() as session:
            result = await session.execute(stmt)
            sp = result.scalars().first()

        if not sp:
            raise NotFound("Pagamento agendado não encontrado.")

        return sp

    async def create(
        self,
        user_id: int,
        amount: Decimal,
        description: str,
        due_date,
    ) -> ScheduledPayment:
        """
        Cria um novo pagamento agendado.

        Args:
            user_id: ID do usuário.
            amount: Valor do pagamento.
            description: Descrição do pagamento.
            due_date: Data de vencimento.

        Returns:
            ScheduledPayment criado.
        """
        sp = ScheduledPayment(
            user_id=user_id,
            amount=amount,
            description=description,
            due_date=due_date,
        )

        async with self.session_manager.get_session() as session:
            session.add(sp)
            await session.commit()
            await session.refresh(sp)

        return sp

    async def update(
        self,
        sp: ScheduledPayment,
        amount: Decimal | None = None,
        description: str | None = None,
        due_date=None,
    ) -> ScheduledPayment:
        """
        Atualiza um pagamento agendado.

        Args:
            sp: ScheduledPayment a atualizar.
            amount: Novo valor (opcional).
            description: Nova descrição (opcional).
            due_date: Nova data de vencimento (opcional).

        Returns:
            ScheduledPayment atualizado.
        """
        if amount is not None:
            sp.amount = amount
        if description is not None:
            sp.description = description
        if due_date is not None:
            sp.due_date = due_date

        async with self.session_manager.get_session() as session:
            session.add(sp)
            await session.commit()
            await session.refresh(sp)

        return sp

    async def delete(self, sp: ScheduledPayment) -> None:
        """
        Deleta um pagamento agendado.

        Args:
            sp: ScheduledPayment a deletar.
        """
        async with self.session_manager.get_session() as session:
            await session.delete(sp)
            await session.commit()

    def _apply_filters(
        self, stmt: select, filters: QueryScheduledPayments
    ) -> select:
        """
        Aplica filtros à consulta.

        Args:
            stmt: Declaração de seleção base.
            filters: Filtros a aplicar.

        Returns:
            Declaração de seleção com filtros aplicados.
        """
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
