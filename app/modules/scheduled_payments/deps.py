from typing import Annotated

from fastapi import Depends, HTTPException, status

from app.modules.scheduled_payments.service import ScheduledPaymentService
from app.modules.scheduled_payments.repository import ScheduledPaymentRepository
from app.modules.scheduled_payments.model import ScheduledPayment
from app.modules.scheduled_payments.schemas import (
    ScheduledPaymentCreate,
    QueryScheduledPayments,
)
from app.utils.bot import is_bot
from app.db.deps import DBSession, UnitOfWorkDep
from app.modules.auth.deps import BotOrUserDep


def get_scheduled_payment_repository(
    session: DBSession,
) -> ScheduledPaymentRepository:

    return ScheduledPaymentRepository(session=session)


ScheduledPaymentRepositoryDep = Annotated[
    ScheduledPaymentRepository,
    Depends(get_scheduled_payment_repository),
]


def get_scheduled_payment_service(
    uow: UnitOfWorkDep,
    repository: ScheduledPaymentRepositoryDep,
) -> ScheduledPaymentService:

    return ScheduledPaymentService(uow=uow, repository=repository)


ScheduledPaymentServiceDep = Annotated[
    ScheduledPaymentService,
    Depends(get_scheduled_payment_service),
]


def scheduled_payments_create_valid_user_id(
    sp_in: ScheduledPaymentCreate,
    user: BotOrUserDep,
) -> ScheduledPaymentCreate:
    """
    Valida se o user_id na criação da transação é válido.

    Args:
        sp_in (ScheduledPaymentCreate): Dados do pagamento agendado a ser criado.
        user (User, optional): Usuário válido. Padrão é Depends(get_valid_user).
    """

    if is_bot(user):
        if sp_in.user_id is None:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Bots devem fornecer um user_id ao criar um pagamento agendado.",
            )
    elif sp_in.user_id is not None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Você não tem permissão para criar "
            "um pagamento agendado para outro usuário.",
        )
    else:
        sp_in.user_id = user.id

    return sp_in


ScheduledPaymentCreateDep = Annotated[
    ScheduledPaymentCreate,
    Depends(scheduled_payments_create_valid_user_id),
]


def query_scheduled_payments(
    user: BotOrUserDep,
    query: QueryScheduledPayments = Depends(),
) -> QueryScheduledPayments:
    """
    Cria um objeto QueryScheduledPayments com o user_id do usuário atual.

    Args:
        user (BotOrUserDep, optional): Usuário válido. Padrão é Depends(get_valid_user).
    """

    if is_bot(user):
        if query.user_id is None:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Bots devem fornecer um user_id ao consultar pagamentos agendados.",
            )
    elif query.user_id is not None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Você não tem permissão para consultar pagamentos agendados de outro usuário.",
        )
    else:
        query.user_id = user.id

    return query


ScheduledPaymentQueryDep = Annotated[
    QueryScheduledPayments,
    Depends(query_scheduled_payments),
]


async def get_valid_scheduled_payment(
    sp_id: int,
    user: BotOrUserDep,
    service: ScheduledPaymentServiceDep,
) -> ScheduledPayment:
    """
    Obtém uma transação específica de um usuário.

    Args:
        sp_id (int): ID da transação a ser obtida.
        user: BotOrUserDep,
        db (AsyncSession, optional): Sessão do banco de dados. Padrão é Depends(get_db).
    """

    return await service.get_for_user(sp_id=sp_id, user=user)


ScheduledPaymentDep = Annotated[
    ScheduledPayment,
    Depends(get_valid_scheduled_payment),
]
