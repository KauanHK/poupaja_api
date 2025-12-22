from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, Select
from sqlalchemy.orm import joinedload
from datetime import datetime
from dataclasses import dataclass

from app.models.scheduled_payments import ScheduledPayment
from app.models.user import User
from app.schemas.scheduled_payments import ScheduledPaymentCreate


@dataclass(frozen=True)
class Filters:
    user_id: int
    start_date: datetime | None = None
    end_date: datetime | None = None
    min_amount: float | None = None
    max_amount: float | None = None
    description_contains: str | None = None


async def create_scheduled_payment(
    db: AsyncSession, 
    user_id: int, 
    sp_in: ScheduledPaymentCreate
) -> ScheduledPayment:
    """
    Cria um pagamento agendado no banco de dados.

    Args:
        db (AsyncSession): Sessão do banco de dados.
        user_id (int): ID do usuário que está criando o pagamento agendado.
        sp_in (ScheduledPaymentCreate): Dados do pagamento agendado a ser criado.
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
    return await get_scheduled_payment(db, user_id, sp.id)

async def get_scheduled_payments(
    db: AsyncSession, 
    filters: Filters,
) -> list[ScheduledPayment]:
    """
    Obtém todas as transações de um usuário específico.
    
    Args:
        db (AsyncSession): Sessão do banco de dados.
        user_id (int): ID do usuário cujas transações serão obtidas.
    """

    base_stmt = (
        select(ScheduledPayment)
        .order_by(ScheduledPayment.due_date.desc())
    )
    stmt = _filter_scheduled_payments_statement(
        base_stmt=base_stmt,
        filters=filters
    )

    res = await db.execute(stmt)
    return res.scalars().all()


async def get_scheduled_payment(
    db: AsyncSession, 
    user_id: int, 
    sp_id: int
) -> ScheduledPayment | None:
    """
    Obtém uma transação específica de um usuário.

    Args:
        db (AsyncSession): Sessão do banco de dados.
        user_id (int): ID do usuário dono da transação.
        tx_id (int): ID da transação a ser obtida.
    """

    stmt = (
        select(ScheduledPayment)
        .where(ScheduledPayment.user_id == user_id, ScheduledPayment.id == sp_id)
    )
    res = await db.execute(stmt)
    return res.scalars().first()


async def delete_scheduled_payment(
    db: AsyncSession, 
    user_id: int, 
    sp_id: int
) -> bool:
    """
    Deleta uma transação específica de um usuário.

    Args:
        db (AsyncSession): Sessão do banco de dados.
        user_id (int): ID do usuário dono da transação.
        sp_id (int): ID da transação a ser deletada.
    
    Returns:
        bool: True se a transação foi deletada, False se não foi encontrada.
    """

    sp = await get_scheduled_payment(db, user_id, sp_id)
    if not sp:
        return False
    await db.delete(sp)
    await db.commit()
    return True


def _filter_scheduled_payments_statement(
    base_stmt: Select,
    filters: Filters
):
    """
    Aplica filtros a uma declaração de seleção de pagamentos agendados.

    Args:
        base_stmt (Select): Declaração de seleção inicial.
        filter (Filter): Filtros a serem aplicados.
    """

    conditions = []
    if filters.user_id is not None:
        conditions.append(ScheduledPayment.user_id == filters.user_id)

    if filters.start_date is not None:
        conditions.append(ScheduledPayment.due_date >= filters.start_date)

    if filters.end_date is not None:
        conditions.append(ScheduledPayment.due_date <= filters.end_date)

    if filters.min_amount is not None:
        conditions.append(ScheduledPayment.amount >= filters.min_amount)

    if filters.max_amount is not None:
        conditions.append(ScheduledPayment.amount <= filters.max_amount)

    if filters.description_contains is not None:
        conditions.append(ScheduledPayment.description.ilike(f"%{filters.description_contains}%"))

    if not conditions:
        return base_stmt
    return base_stmt.where(*conditions)
