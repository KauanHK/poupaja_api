"""Service para ScheduledPayment."""

from decimal import Decimal

from app.common.paginator import PaginatedResponse
from app.modules.scheduled_payments.model import ScheduledPayment
from app.modules.scheduled_payments.repository import ScheduledPaymentRepository
from app.modules.scheduled_payments.schemas import (
    ScheduledPaymentCreate,
    QueryScheduledPayments,
)


class ScheduledPaymentService:
    """Service para lógica de negócio de pagamentos agendados."""

    def __init__(self, scheduled_payment_repo: ScheduledPaymentRepository):
        self.scheduled_payment_repo = scheduled_payment_repo

    async def paginate(
        self,
        skip: int = 0,
        limit: int = 10,
        filters: QueryScheduledPayments | None = None,
    ) -> PaginatedResponse:
        """
        Obtém uma página de pagamentos agendados.

        Args:
            skip: Número de registros a pular.
            limit: Número máximo de registros a retornar.
            filters: Filtros a aplicar.

        Returns:
            PaginatedResponse com pagamentos agendados.
        """
        return await self.scheduled_payment_repo.fetch_page(
            skip=skip, limit=limit, filters=filters
        )

    async def get(self, sp_id: int) -> ScheduledPayment:
        """
        Obtém um pagamento agendado pelo ID.

        Args:
            sp_id: ID do pagamento agendado.

        Returns:
            ScheduledPayment encontrado.
        """
        return await self.scheduled_payment_repo.get_by_id(sp_id)

    async def get_user(
        self, user_id: int, sp_id: int
    ) -> ScheduledPayment:
        """
        Obtém um pagamento agendado do usuário.

        Args:
            user_id: ID do usuário.
            sp_id: ID do pagamento agendado.

        Returns:
            ScheduledPayment encontrado.
        """
        return await self.scheduled_payment_repo.get_by_user_and_id(user_id, sp_id)

    async def create(self, sp_in: ScheduledPaymentCreate) -> ScheduledPayment:
        """
        Cria um novo pagamento agendado.

        Args:
            sp_in: Dados do pagamento agendado.

        Returns:
            ScheduledPayment criado.
        """
        return await self.scheduled_payment_repo.create(
            user_id=sp_in.user_id,
            amount=sp_in.amount,
            description=sp_in.description,
            due_date=sp_in.due_date,
        )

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
        return await self.scheduled_payment_repo.update(
            sp=sp,
            amount=amount,
            description=description,
            due_date=due_date,
        )

    async def delete(self, sp: ScheduledPayment) -> None:
        """
        Deleta um pagamento agendado.

        Args:
            sp: ScheduledPayment a deletar.
        """
        await self.scheduled_payment_repo.delete(sp)
