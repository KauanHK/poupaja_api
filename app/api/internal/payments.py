"""Router para endpoints de pagamentos."""

from fastapi import APIRouter, Depends, status

from app.modules.payments.schemas import (
    PaymentRead,
    PaymentUpdate,
    PaginatedPayments,
    QueryPayments,
)
from app.modules.payments.deps import (
    PaymentServiceDep,
    PaymentCreateDep,
)

router = APIRouter()


@router.get("/", response_model=PaginatedPayments)
async def list_payments(
    service: PaymentServiceDep,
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
    service: PaymentServiceDep,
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
    service: PaymentServiceDep,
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
    service: PaymentServiceDep,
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
    service: PaymentServiceDep,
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
