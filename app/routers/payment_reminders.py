"""Router para endpoints de lembretes de pagamento."""

from fastapi import APIRouter, Depends, status

from app.schemas.payment_reminders import (
    PaymentReminderRead,
    PaginatedPaymentReminders,
    QueryPaymentReminders,
)
from app.dependencies.cakto import (
    BotOrAdminPaymentReminderServiceDep,
    BotOrUserPaymentReminderServiceDep,
    PaymentReminderCreateDep,
)

router = APIRouter()


@router.get("/", response_model=PaginatedPaymentReminders)
async def list_payment_reminders(
    service: BotOrUserPaymentReminderServiceDep,
    query: QueryPaymentReminders = Depends(),
):
    """
    Lista lembretes de pagamento com paginação.

    Args:
        service: Serviço de lembretes de pagamento.
        query: Filtros de busca e paginação.

    Returns:
        PaginatedPaymentReminders: Lista paginada de lembretes.
    """

    return await service.get_paginated(
        filters=query,
        page=query.page,
        page_size=query.page_size,
    )


@router.post(
    "/", response_model=PaymentReminderRead, status_code=status.HTTP_201_CREATED
)
async def create_payment_reminder(
    data: PaymentReminderCreateDep,
    service: BotOrAdminPaymentReminderServiceDep,
):
    """
    Cria um novo lembrete de pagamento.

    Args:
        data: Dados do lembrete a ser criado.
        service: Serviço de lembretes de pagamento.

    Returns:
        PaymentReminderRead: Lembrete criado.
    """

    return await service.create(data=data)


@router.get("/{reminder_id}", response_model=PaymentReminderRead)
async def get_payment_reminder(
    reminder_id: int,
    service: BotOrUserPaymentReminderServiceDep,
):
    """
    Obtém um lembrete de pagamento por ID.

    Args:
        reminder_id: ID do lembrete.
        service: Serviço de lembretes de pagamento.

    Returns:
        PaymentReminderRead: Lembrete encontrado.
    """

    return await service.get_by_id(reminder_id=reminder_id)


@router.delete("/{reminder_id}")
async def delete_payment_reminder(
    reminder_id: int,
    service: BotOrAdminPaymentReminderServiceDep,
):
    """
    Deleta um lembrete de pagamento.

    Args:
        reminder_id: ID do lembrete a deletar.
        service: Serviço de lembretes de pagamento.

    Returns:
        dict: Mensagem de sucesso.
    """

    return await service.delete(reminder_id=reminder_id)


@router.get("/payment/{payment_id}")
async def get_payment_reminders(
    payment_id: int,
    service: BotOrUserPaymentReminderServiceDep,
):
    """
    Obtém todos os lembretes de um pagamento.

    Args:
        payment_id: ID do pagamento.
        service: Serviço de lembretes de pagamento.

    Returns:
        list[PaymentReminderRead]: Lista de lembretes do pagamento.
    """

    return await service.get_by_payment_id(payment_id=payment_id)
