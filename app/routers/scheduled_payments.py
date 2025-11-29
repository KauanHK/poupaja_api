from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List

from app.schemas.scheduled_payments import ScheduledPaymentCreate, ScheduledPaymentRead
from app.db.session import get_db
from app.routers.users import get_current_user_id
from app.models.scheduled_payments import ScheduledPayment

router = APIRouter()


@router.post("/", response_model=ScheduledPaymentRead, status_code=status.HTTP_201_CREATED)
async def create(
    sp_in: ScheduledPaymentCreate,
    db: AsyncSession = Depends(get_db),
    user_id: int = Depends(get_current_user_id)
):
    """
    Cria um novo pagamento agendado.

    Args:
        sp_in (ScheduledPaymentCreate): Dados do pagamento agendado a ser criado.
        db (AsyncSession, optional): Sessão do banco de dados. Padrão é Depends(get_db).
        user_id (int, optional): ID do usuário atual. Padrão é Depends(get_current_user_id).
    """

    sp = ScheduledPayment(
        user_id=user_id,
        amount=sp_in.amount,
        description=sp_in.description,
        due_date=sp_in.due_date,
    )
    db.add(sp)
    await db.commit()
    await db.refresh(sp)
    return sp


@router.get("/", response_model=List[ScheduledPaymentRead])
async def list_sp(
    db: AsyncSession = Depends(get_db),
    user_id: int = Depends(get_current_user_id)
):
    """
    Lista todos os pagamentos agendados do usuário atual.

    Args:
        db (AsyncSession, optional): Sessão do banco de dados. Padrão é Depends(get_db).
        user_id (int, optional): ID do usuário atual. Padrão é Depends(get_current_user_id).
    """

    stmt = select(ScheduledPayment).where(ScheduledPayment.user_id == user_id)
    res = await db.execute(stmt)
    return res.scalars().all()


@router.get("/{sp_id}", response_model=ScheduledPaymentRead)
async def get_sp(
    sp_id: int,
    db: AsyncSession = Depends(get_db),
    user_id: int = Depends(get_current_user_id)
):
    """
    Lista um pagamento agendado específico do usuário atual.

    Args:
        sp_id (int): ID do pagamento agendado a ser obtido.
        db (AsyncSession, optional): Sessão do banco de dados. Padrão é Depends(get_db).
        user_id (int, optional): ID do usuário atual. Padrão é Depends(get_current_user_id).
    """

    stmt = select(ScheduledPayment).where(ScheduledPayment.user_id == user_id, ScheduledPayment.id == sp_id)
    res = await db.execute(stmt)
    sp = res.scalars().first()
    if not sp:
        raise HTTPException(status_code=404, detail="Scheduled payment not found")
    return sp


@router.delete("/{sp_id}")
async def delete_sp(
    sp_id: int,
    db: AsyncSession = Depends(get_db),
    user_id: int = Depends(get_current_user_id)
):
    """
    Exclui um pagamento agendado específico do usuário atual.

    Args:
        sp_id (int): ID do pagamento agendado a ser excluído.
        db (AsyncSession, optional): Sessão do banco de dados. Padrão é Depends(get_db).
        user_id (int, optional): ID do usuário atual. Padrão é Depends(get_current_user_id).
    """
    
    stmt = select(ScheduledPayment).where(ScheduledPayment.user_id == user_id, ScheduledPayment.id == sp_id)
    res = await db.execute(stmt)
    sp = res.scalars().first()
    if not sp:
        raise HTTPException(status_code=404, detail="Scheduled payment not found")
    await db.delete(sp)
    await db.commit()
    return {"detail": "deleted"}
