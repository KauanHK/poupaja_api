"""Service para ScheduledPayment."""

from pydantic import TypeAdapter

from app.db.uow import UnitOfWork
from app.modules.scheduled_payments.schemas import (
    ScheduledPaymentRead,
    ScheduledPaymentsPaginated,
    ScheduledPaymentCreate,
    QueryScheduledPayments,
)
from app.modules.scheduled_payments.model import ScheduledPayment
from app.modules.scheduled_payments.repository import ScheduledPaymentRepository
from app.modules.users.model import User
from app.utils.bot import is_bot

scheduled_payment_read_adapter = TypeAdapter(list[ScheduledPaymentRead])


class ScheduledPaymentService:
    """Service para lógica de negócio de pagamentos agendados."""

    def __init__(self, uow: UnitOfWork, repository: ScheduledPaymentRepository) -> None:
        self.uow = uow
        self.repo = repository

    async def paginate(
        self,
        page: int,
        page_size: int,
        filters: QueryScheduledPayments | None = None,
    ) -> ScheduledPaymentsPaginated:
        """Obtém uma página de pagamentos agendados."""

        items = await self.repo.fetch_page(
            page=page,
            page_size=page_size,
            filters=filters,
        )
        total = await self.repo.count(filters=filters)

        return ScheduledPaymentsPaginated(
            items=scheduled_payment_read_adapter.validate_python(items),
            total=total,
            page=page,
            page_size=page_size,
        )

    async def get(self, sp_id: int) -> ScheduledPayment:
        """Obtém um pagamento agendado pelo ID."""

        return await self.repo.get_by_id(sp_id)

    async def get_for_user(self, sp_id: int, user: User) -> ScheduledPayment:
        """Obtém pagamento garantindo propriedade, exceto para bots/admins."""

        if is_bot(user) or user.is_admin:
            return await self.get(sp_id)

        return await self.repo.get_by_user_and_id(user_id=user.id, sp_id=sp_id)

    async def create(self, sp_in: ScheduledPaymentCreate) -> ScheduledPayment:
        """Cria um novo pagamento agendado e realiza commit."""

        async with self.uow:
            return await self.repo.create(sp_in)

    async def delete(self, sp: ScheduledPayment) -> None:
        """Remove um pagamento agendado e realiza commit."""

        async with self.uow:
            await self.repo.delete(sp)
