"""Router para endpoints de pagamentos agendados."""

from fastapi import APIRouter, Depends, status

from app.modules.scheduled_payments.model import ScheduledPayment
from app.modules.auth.deps import BotOrUserDep
from app.modules.scheduled_payments.schemas import (
    ScheduledPaymentCreate,
    ScheduledPaymentRead,
    QueryScheduledPayments,
    ScheduledPaymentsPaginated,
)
from app.modules.scheduled_payments.deps import (
    ScheduledPaymentCreateDep,
    ScheduledPaymentDep,
    ScheduledPaymentQueryDep,
    ScheduledPaymentServiceDep,
)

router = APIRouter()


@router.get("/", response_model=ScheduledPaymentsPaginated)
async def list_sp(
    query: ScheduledPaymentQueryDep,
    service: ScheduledPaymentServiceDep,
):
    """
    Lista todos os pagamentos agendados do usuário atual.

    Args:
        db (AsyncSession, optional):
            Sessão do banco de dados. Padrão é Depends(get_db).
        user_id (int, optional):
            ID do usuário atual. Padrão é Depends(get_current_user_id).
    """

    return await service.paginate(
        page=query.page,
        page_size=query.page_size,
        filters=query,
    )


@router.post(
    "/", response_model=ScheduledPaymentRead, status_code=status.HTTP_201_CREATED
)
async def create(
    sp_in: ScheduledPaymentCreateDep,
    service: ScheduledPaymentServiceDep,
):
    """
    Cria um novo pagamento agendado.

    Args:
        sp_in (ScheduledPaymentCreate):
            Dados do pagamento agendado a ser criado.
        db (AsyncSession, optional):
            Sessão do banco de dados. Padrão é Depends(get_db).
        user_id (int, optional):
            ID do usuário atual. Padrão é Depends(get_current_user_id).
    """

    return await service.create(sp_in=sp_in)


@router.get("/{sp_id}", response_model=ScheduledPaymentRead)
async def get_sp(
    scheduled_payment: ScheduledPaymentDep,
):
    """
    Lista um pagamento agendado específico do usuário atual.

    Args:
        sp_id (int):
            ID do pagamento agendado a ser obtido.
        db (AsyncSession, optional):
            Sessão do banco de dados. Padrão é Depends(get_db).
        user_id (int, optional):
            ID do usuário atual. Padrão é Depends(get_current_user_id).
    """

    return scheduled_payment


@router.delete("/{sp_id}", status_code=status.HTTP_200_OK)
async def delete_sp(
    scheduled_payment: ScheduledPaymentDep,
    service: ScheduledPaymentServiceDep,
):
    """
    Exclui um pagamento agendado específico do usuário atual.

    Args:
        sp_id (int): ID do pagamento agendado a ser excluído.
        db (AsyncSession, optional): Sessão do banco de dados. Padrão é Depends(get_db).
        user (User, optional): Usuário atual. Padrão é Depends(get_current_user).
    """

    await service.delete(sp=scheduled_payment)
    return {"detail": "Scheduled payment deleted successfully"}
