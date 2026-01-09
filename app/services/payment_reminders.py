"""Service para lógica de negócio de lembretes de pagamento."""

from app.core.exceptions import CaktoError
from app.repositories.payment_reminders import PaymentReminderRepository
from app.repositories.payments import PaymentRepository
from app.services.base import BaseService
from app.schemas.payment_reminders import (
    PaymentReminderCreate,
    PaymentReminderRead,
    QueryPaymentReminders,
    PaginatedPaymentReminders,
)
from app.core.types.common import Id
from app.models.cakto.payments import PaymentStatus
from app.models.cakto.payment_reminders import PaymentReminder


class PaymentReminderService(BaseService):
    """Service para operações de negócio com lembretes de pagamento."""

    def __init__(
        self,
        reminder_repo: PaymentReminderRepository,
        payment_repo: PaymentRepository,
    ):
        super().__init__(
            repo=reminder_repo,
            schema_model=PaymentReminderRead,
            paginated_model=PaginatedPaymentReminders,
        )
        self.repo: PaymentReminderRepository
        self.payment_repo = payment_repo

    async def create(self, data: PaymentReminderCreate) -> PaymentReminderRead:
        """
        Cria um novo lembrete de pagamento.

        Args:
            data: Dados do lembrete a ser criado.

        Returns:
            PaymentReminderRead: Lembrete criado.

        Raises:
            NotFound: Se pagamento não existe.
        """

        payment = await self.payment_repo.get_by_id(data.payment_id)

        if payment.status != PaymentStatus.PIX_GERADO:
            raise CaktoError(
                f"Cannot create reminder for payment with status {payment.status}"
            )

        reminder = PaymentReminder(**data.model_dump())
        created = await self.repo.create(reminder)
        return PaymentReminderRead.model_validate(created)

    async def get_by_id(self, reminder_id: int) -> PaymentReminderRead:
        """
        Obtém um lembrete por ID.

        Args:
            reminder_id: ID do lembrete.

        Returns:
            PaymentReminderRead: Lembrete encontrado.

        Raises:
            NotFound: Se lembrete não existe.
        """

        reminder = await self.repo.get_by_id(reminder_id)
        return PaymentReminderRead.model_validate(reminder)

    async def delete(self, reminder_id: int) -> dict:
        """
        Deleta um lembrete de pagamento.

        Args:
            reminder_id: ID do lembrete a deletar.

        Returns:
            dict: Mensagem de sucesso.

        Raises:
            NotFound: Se lembrete não existe.
        """

        reminder = await self.repo.get_by_id(reminder_id)
        await self.repo.delete(reminder)
        return {"message": f"PaymentReminder {reminder_id} deleted successfully"}

    async def get_by_payment_id(self, payment_id: int) -> list[PaymentReminderRead]:
        """
        Obtém todos os lembretes de um pagamento.

        Args:
            payment_id: ID do pagamento.

        Returns:
            list[PaymentReminderRead]: Lista de lembretes do pagamento.

        Raises:
            NotFound: Se pagamento não existe.
        """

        # Valida se o pagamento existe
        await self.payment_repo.get_by_id(payment_id)

        reminders = await self.repo.get_by_payment_id(payment_id)
        return [PaymentReminderRead.model_validate(r) for r in reminders]

    async def get_paginated(
        self,
        filters: QueryPaymentReminders | None = None,
        page: int = 1,
        page_size: int = 20,
    ) -> PaginatedPaymentReminders:
        """
        Retorna lembretes paginados.

        Args:
            filters: Filtros opcionais.
            page: Número da página.
            page_size: Itens por página.

        Returns:
            PaginatedPaymentReminders: Lembretes paginados.
        """

        page = max(page, 1)
        page_size = min(max(page_size, 1), 100)

        total = await self.repo.count(filters=filters)
        offset = (page - 1) * page_size

        items = await self.repo.get_list(
            filters=filters,
            limit=page_size,
            offset=offset,
        )

        items_read = [PaymentReminderRead.model_validate(item) for item in items]

        return PaginatedPaymentReminders(
            items=items_read,
            total=total,
            page=page,
            page_size=page_size,
        )
