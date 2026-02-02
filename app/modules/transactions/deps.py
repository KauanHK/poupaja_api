from typing import Annotated

from fastapi import Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.modules.transactions import service
from app.modules.transactions.schemas import TransactionCreate, QueryTransactions
from app.modules.users.model import User
from app.modules.transactions.model import Transaction
from app.modules.auth.deps import BotOrAdminUserDep, BotOrUserDep
from app.utils.bot import is_bot
from app.modules.transactions.repository import TransactionRepository
from app.modules.transactions.service import TransactionService
from app.db.deps import DBSession, UnitOfWorkDep
from app.modules.categories.deps import CategoryServiceDep


def get_transaction_repository(db: DBSession) -> TransactionRepository:
    """Factory para criar TransactionRepository."""
    return TransactionRepository(db)


def get_transaction_service(
    uow: UnitOfWorkDep,
    transaction_repo: TransactionRepository = Depends(get_transaction_repository),
) -> TransactionService:
    """Factory para criar TransactionService."""
    return TransactionService(uow=uow, transaction_repo=transaction_repo)


def get_logged_user_transaction_service(
    _: BotOrUserDep,
    service: TransactionService = Depends(get_transaction_service),
) -> TransactionService:
    """Factory para criar TransactionService para usuários logados."""
    return service


def get_bot_or_admin_transaction_service(
    _: BotOrAdminUserDep,
    service: TransactionService = Depends(get_transaction_service),
) -> TransactionService:
    """Factory para criar TransactionService para bots ou administradores."""
    return service


async def get_transaction_create(
    tx_in: TransactionCreate,
    category_service: CategoryServiceDep,
    user: BotOrUserDep,
) -> TransactionCreate:
    """
    Valida se o user_id na criação da transação é válido.

    Args:
        tx_in (TransactionCreate): Dados da transação a ser criada.
        user (User, optional): Usuário válido. Padrão é Depends(get_valid_user).
    """

    if is_bot(user):
        if tx_in.user_id is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Bots devem fornecer um user_id ao criar uma transação.",
            )

    elif tx_in.user_id is not None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Você não tem permissão para criar "
            "uma transação para outro usuário.",
        )
    else:
        tx_in.user_id = user.id

    await category_service.get_by_id(tx_in.category_id)
    return tx_in


def get_query_transactions(
    user: BotOrUserDep,
    query: QueryTransactions = Depends(),
) -> QueryTransactions:
    """
    Cria um objeto QueryTransactions com o user_id do usuário atual.

    Args:
        user (User, optional): Usuário válido. Padrão é Depends(get_valid_user).
    """

    if is_bot(user):
        if query.user_id is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Bots devem fornecer um user_id ao consultar transações.",
            )

    elif query.user_id is not None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Você não tem permissão para consultar "
            "transações de outro usuário.",
        )
    else:
        query.user_id = user.id
    
    return query


async def get_by_id_in_query(
    tx_id: int,
    user: BotOrUserDep,
    service: TransactionService = Depends(get_transaction_service),
) -> Transaction:
    """
    Obtém uma transação específica de um usuário.

    Args:
        tx_id (int): ID da transação a ser obtida.
        user (User, optional): Usuário válido. Padrão é Depends(get_valid_user).
        db (AsyncSession, optional): Sessão do banco de dados. Padrão é Depends(get_db).
    """

    if is_bot(user) or user.is_admin:
        return await service.repo.get_by_id(id=tx_id)

    return await service.get(transaction_id=tx_id, user=user)


TransactionsServiceDep = Annotated[TransactionService, Depends(get_transaction_service)]

BotOrAdminTransactionServiceDep = Annotated[
    TransactionService, Depends(get_bot_or_admin_transaction_service)
]

BotOrUserTransactionServiceDep = Annotated[
    TransactionService, Depends(get_logged_user_transaction_service)
]

TransactionCreateDep = Annotated[TransactionCreate, Depends(get_transaction_create)]
QueryTransactionsDep = Annotated[QueryTransactions, Depends(get_query_transactions)]
TransactionDep = Annotated[Transaction, Depends(get_by_id_in_query)]
