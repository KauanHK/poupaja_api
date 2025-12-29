from fastapi import Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.models.scheduled_payments import ScheduledPayment
from app.schemas.scheduled_payments import QueryScheduledPayments
from app.services import scheduled_payment_service
from app.schemas.scheduled_payments import (
    ScheduledPaymentCreate,
    QueryScheduledPayments
)
from app.models.user import User
from app.dependencies.auth import get_bot_or_logged_user
from app.utils.bot import is_bot


def scheduled_payments_create_valid_user_id(
    sp_in: ScheduledPaymentCreate,
    user: User = Depends(get_bot_or_logged_user)
) -> ScheduledPaymentCreate:
    """
    Valida se o user_id na criação da transação é válido.

    Args:
        sp_in (ScheduledPaymentCreate): Dados do pagamento agendado a ser criado.
        user (User, optional): Usuário válido. Padrão é Depends(get_valid_user).
    """

    if not is_bot(user) and not user.is_admin:
        if sp_in.user_id is not None:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail='Você não tem permissão para criar um pagamento agendado para outro usuário.',
            )
        sp_in.user_id = user.id
    return sp_in


def query_scheduled_payments(
    user: User = Depends(get_bot_or_logged_user),
    query: QueryScheduledPayments = Depends(),
) -> QueryScheduledPayments:
    """
    Cria um objeto QueryScheduledPayments com o user_id do usuário atual.

    Args:
        user (User, optional): Usuário válido. Padrão é Depends(get_valid_user).
    """

    if not is_bot(user) and not user.is_admin:
        if query.user_id is not None:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail='Você não tem permissão para consultar transações de outro usuário.',
            )
        query.user_id = user.id
    
    return query


async def get_valid_scheduled_payment(
    sp_id: int,
    user: User = Depends(get_bot_or_logged_user),
    db: AsyncSession = Depends(get_db),
) -> ScheduledPayment:
    """
    Obtém uma transação específica de um usuário.

    Args:
        sp_id (int): ID da transação a ser obtida.
        user (User, optional): Usuário válido. Padrão é Depends(get_valid_user).
        db (AsyncSession, optional): Sessão do banco de dados. Padrão é Depends(get_db).
    """

    if is_bot(user) or user.is_admin:
        return await scheduled_payment_service.get_scheduled_payment(
            db=db,
            sp_id=sp_id
        )
    
    return await scheduled_payment_service.get_user_scheduled_payment(
        db=db,
        user_id=user.id,
        sp_id=sp_id
    )
