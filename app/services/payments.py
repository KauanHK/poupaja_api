"""Service para lógica de negócio de pagamentos."""

from app.repositories.payments import PaymentRepository
from app.services.base import BaseService
from app.schemas.payments import (
    PaymentCreate,
    PaymentRead,
    PaymentUpdate,
    QueryPayments,
    PaginatedPayments,
)
from app.models.cakto.payments import Payment, PaymentStatus
from app.models.users import User
from app.core.exceptions import CaktoError
from app.services.payment_reminders import PaymentReminderService


class PaymentService(BaseService):
    """Service para operações de negócio com pagamentos."""

    def __init__(
        self, payment_repo: PaymentRepository, reminder_service: PaymentReminderService
    ) -> None:

        super().__init__(
            repo=payment_repo,
            schema_model=PaymentRead,
            paginated_model=PaginatedPayments,
        )

        self.repo: PaymentRepository
        self.reminder_service = reminder_service

    async def create(self, data: PaymentCreate) -> PaymentRead:
        """
        Cria um novo pagamento.

        Args:
            data: Dados do pagamento a ser criado.

        Returns:
            PaymentRead: Pagamento criado.
        """

        payment = Payment(**data.model_dump())
        created = await self.repo.create(payment)
        return PaymentRead.model_validate(created)

    async def get_by_id(self, payment_id: int) -> PaymentRead:
        """
        Obtém um pagamento por ID.

        Args:
            payment_id: ID do pagamento.

        Returns:
            PaymentRead: Pagamento encontrado.

        Raises:
            NotFound: Se pagamento não existe.
        """

        payment = await self.repo.get_by_id(payment_id)
        return PaymentRead.model_validate(payment)

    async def update(self, payment_id: int, data: PaymentUpdate) -> PaymentRead:
        """
        Atualiza um pagamento.

        Args:
            payment_id: ID do pagamento a atualizar.
            data: Dados a serem atualizados.

        Returns:
            PaymentRead: Pagamento atualizado.

        Raises:
            NotFound: Se pagamento não existe.
        """

        payment: Payment = await self.repo.get_by_id(payment_id)

        update_data = data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(payment, field, value)

        if (
            payment.status == PaymentStatus.PURCHASE_APPROVED
            and payment.paid_at is None
        ):
            raise CaktoError("paid_at must be set when status is PURCHASE_APPROVED")
        if payment.status == PaymentStatus.REFUNDED and payment.refunded_at is None:
            raise CaktoError("refunded_at must be set when status is REFUNDED")

        updated = await self.repo.update(payment)
        return PaymentRead.model_validate(updated)

    async def delete(self, payment_id: int) -> dict:
        """
        Deleta um pagamento.

        Args:
            payment_id: ID do pagamento a deletar.

        Returns:
            dict: Mensagem de sucesso.

        Raises:
            NotFound: Se pagamento não existe.
        """

        payment = await self.repo.get_by_id(payment_id)
        await self.repo.delete(payment)
        return {"message": f"Payment {payment_id} deleted successfully"}

    async def get_by_user_id(self, user: User) -> list[PaymentRead]:
        """
        Obtém todos os pagamentos de um usuário.

        Args:
            user: Usuário dono dos pagamentos.

        Returns:
            list[PaymentRead]: Lista de pagamentos do usuário.
        """

        payments = await self.repo.get_by_user_id(user.id)
        return [PaymentRead.model_validate(p) for p in payments]

    async def get_paginated(
        self,
        filters: QueryPayments | None = None,
        page: int = 1,
        page_size: int = 20,
    ) -> PaginatedPayments:
        """
        Retorna pagamentos paginados.

        Args:
            filters: Filtros opcionais.
            page: Número da página.
            page_size: Itens por página.

        Returns:
            PaginatedPayments: Pagamentos paginados.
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

        items_read = [PaymentRead.model_validate(item) for item in items]

        return PaginatedPayments(
            items=items_read,
            total=total,
            page=page,
            page_size=page_size,
        )
