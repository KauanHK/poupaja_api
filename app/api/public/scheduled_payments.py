"""Router para endpoints de pagamentos agendados."""

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.scheduled_payments.schemas import (
    ScheduledPaymentCreate,
    ScheduledPaymentRead,
    QueryScheduledPayments,
)
from app.db.session import get_db
from app.modules.scheduled_payments.service import (
    get_scheduled_payments,
    create_scheduled_payment,
    delete_scheduled_payment,
)
from app.modules.scheduled_payments.deps import (
    get_valid_scheduled_payment,
    scheduled_payments_create_valid_user_id,
    query_scheduled_payments,
)

router = APIRouter()


@router.get("/", response_model=list[ScheduledPaymentRead])
async def list_sp(
    db: AsyncSession = Depends(get_db),
    query: QueryScheduledPayments = Depends(query_scheduled_payments),
):
    """
    Lista todos os pagamentos agendados do usuário atual.

    Args:
        db (AsyncSession, optional):
            Sessão do banco de dados. Padrão é Depends(get_db).
        user_id (int, optional):
            ID do usuário atual. Padrão é Depends(get_current_user_id).
    """

    return await get_scheduled_payments(
        db=db,
        filters=query,
    )


@router.post(
    "/", response_model=ScheduledPaymentRead, status_code=status.HTTP_201_CREATED
)
async def create(
    sp_in: ScheduledPaymentCreate = Depends(scheduled_payments_create_valid_user_id),
    db: AsyncSession = Depends(get_db),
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

    return await create_scheduled_payment(db=db, sp_in=sp_in)


@router.get("/{sp_id}", response_model=ScheduledPaymentRead)
async def get_sp(
    scheduled_payment: ScheduledPaymentRead = Depends(get_valid_scheduled_payment),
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
    scheduled_payment: ScheduledPaymentRead = Depends(get_valid_scheduled_payment),
    db: AsyncSession = Depends(get_db),
):
    """
    Exclui um pagamento agendado específico do usuário atual.

    Args:
        sp_id (int): ID do pagamento agendado a ser excluído.
        db (AsyncSession, optional): Sessão do banco de dados. Padrão é Depends(get_db).
        user (User, optional): Usuário atual. Padrão é Depends(get_current_user).
    """

    await delete_scheduled_payment(db=db, sp=scheduled_payment)
    return {"detail": "Scheduled payment deleted successfully"}
