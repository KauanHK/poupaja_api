from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from datetime import datetime

from app.models.user import User
from app.schemas.scheduled_payments import ScheduledPaymentCreate, ScheduledPaymentRead
from app.db.session import get_db
from app.routers.users import get_current_user
from app.services.scheduled_payment_service import (
    get_scheduled_payments,
    get_scheduled_payment,
    create_scheduled_payment,
    delete_scheduled_payment,
    Filters as ScheduledPaymentsFilters,
)

router = APIRouter()


@router.post("/", response_model=ScheduledPaymentRead, status_code=status.HTTP_201_CREATED)
async def create(
    sp_in: ScheduledPaymentCreate,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Cria um novo pagamento agendado.

    Args:
        sp_in (ScheduledPaymentCreate): Dados do pagamento agendado a ser criado.
        db (AsyncSession, optional): Sessão do banco de dados. Padrão é Depends(get_db).
        user_id (int, optional): ID do usuário atual. Padrão é Depends(get_current_user_id).
    """

    return await create_scheduled_payment(
        db=db,
        user_id=user.id,
        sp_in=sp_in
    )


@router.get("/", response_model=list[ScheduledPaymentRead])
async def list_sp(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    start_date: datetime | None = None,
    end_date: datetime | None = None,
    min_amount: float | None = None,
    max_amount: float | None = None,
    description_contains: str | None = None,
):
    """
    Lista todos os pagamentos agendados do usuário atual.

    Args:
        db (AsyncSession, optional): Sessão do banco de dados. Padrão é Depends(get_db).
        user_id (int, optional): ID do usuário atual. Padrão é Depends(get_current_user_id).
    """

    return await get_scheduled_payments(
        db=db,
        filters=ScheduledPaymentsFilters(
            user_id=user.id,
            start_date=start_date,
            end_date=end_date,
            min_amount=min_amount,
            max_amount=max_amount,
            description_contains=description_contains,
        )
    )


@router.get("/{sp_id}", response_model=ScheduledPaymentRead)
async def get_sp(
    sp_id: int,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Lista um pagamento agendado específico do usuário atual.

    Args:
        sp_id (int): ID do pagamento agendado a ser obtido.
        db (AsyncSession, optional): Sessão do banco de dados. Padrão é Depends(get_db).
        user_id (int, optional): ID do usuário atual. Padrão é Depends(get_current_user_id).
    """

    sp = await get_scheduled_payment(
        db=db,
        user_id=user.id,
        sp_id=sp_id
    )
    if not sp:
        raise HTTPException(status_code=404, detail="Scheduled payment not found")
    return sp


@router.delete("/{sp_id}", status_code=status.HTTP_200_OK)
async def delete_sp(
    sp_id: int,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Exclui um pagamento agendado específico do usuário atual.

    Args:
        sp_id (int): ID do pagamento agendado a ser excluído.
        db (AsyncSession, optional): Sessão do banco de dados. Padrão é Depends(get_db).
        user (User, optional): Usuário atual. Padrão é Depends(get_current_user).
    """

    success = await delete_scheduled_payment(
        db=db,
        user_id=user.id,
        sp_id=sp_id
    )
    if not success:
        raise HTTPException(status_code=404, detail="Scheduled payment not found")
    return {"detail": "Scheduled payment deleted successfully"}
