"""Router para endpoints de pagamentos."""

from fastapi import APIRouter, Depends, status

from app.schemas.payments import (
    PaymentRead,
    PaymentUpdate,
    PaginatedPayments,
    QueryPayments,
)
from app.dependencies.cakto import (
    BotOrAdminPaymentServiceDep,
    BotOrUserPaymentServiceDep,
    PaymentCreateDep,
)

router = APIRouter()


@router.get("/", response_model=PaginatedPayments)
async def list_payments(
    service: BotOrUserPaymentServiceDep,
    query: QueryPayments = Depends(),
):
    """
    Lista pagamentos com paginação.

    Args:
        service: Serviço de pagamentos.
        query: Filtros de busca e paginação.

    Returns:
        PaginatedPayments: Lista paginada de pagamentos.
    """

    return await service.get_paginated(
        filters=query,
        page=query.page,
        page_size=query.page_size,
    )


@router.post("/", response_model=PaymentRead, status_code=status.HTTP_201_CREATED)
async def create_payment(
    data: PaymentCreateDep,
    service: BotOrAdminPaymentServiceDep,
):
    """
    Cria um novo pagamento.

    Args:
        data: Dados do pagamento a ser criado.
        service: Serviço de pagamentos.

    Returns:
        PaymentRead: Pagamento criado.
    """

    return await service.create(data=data)


@router.get("/{payment_id}", response_model=PaymentRead)
async def get_payment(
    payment_id: int,
    service: BotOrUserPaymentServiceDep,
):
    """
    Obtém um pagamento por ID.

    Args:
        payment_id: ID do pagamento.
        service: Serviço de pagamentos.

    Returns:
        PaymentRead: Pagamento encontrado.
    """

    return await service.get_by_id(payment_id=payment_id)


@router.patch("/{payment_id}", response_model=PaymentRead)
async def update_payment(
    payment_id: int,
    data: PaymentUpdate,
    service: BotOrAdminPaymentServiceDep,
):
    """
    Atualiza um pagamento.

    Args:
        payment_id: ID do pagamento.
        data: Dados a serem atualizados.
        service: Serviço de pagamentos.

    Returns:
        PaymentRead: Pagamento atualizado.
    """

    return await service.update(payment_id=payment_id, data=data)


@router.delete("/{payment_id}")
async def delete_payment(
    payment_id: int,
    service: BotOrAdminPaymentServiceDep,
):
    """
    Deleta um pagamento.

    Args:
        payment_id: ID do pagamento a deletar.
        service: Serviço de pagamentos.

    Returns:
        dict: Mensagem de sucesso.
    """

    return await service.delete(payment_id=payment_id)
