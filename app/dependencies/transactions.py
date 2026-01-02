from fastapi import Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.services import transaction
from app.schemas.transactions import TransactionCreate, QueryTransactions
from app.models.user import User
from app.models.transactions import Transaction
from app.dependencies.auth import get_bot_or_logged_user
from app.dependencies.services import CategoryServiceDep
from app.utils.bot import is_bot


async def get_transaction_create(
    tx_in: TransactionCreate,
    user: User = Depends(get_bot_or_logged_user),
    category_service: CategoryServiceDep = None,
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

    elif not user.is_admin:
        if tx_in.user_id is not None:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Você não tem permissão para criar "
                "uma transação para outro usuário.",
            )
        tx_in.user_id = user.id

    if tx_in.category_id is not None:
        await category_service.get_by_id(tx_in.category_id)

    return tx_in


def query_transactions(
    user: User = Depends(get_bot_or_logged_user),
    query: QueryTransactions = Depends(),
) -> QueryTransactions:
    """
    Cria um objeto QueryTransactions com o user_id do usuário atual.

    Args:
        user (User, optional): Usuário válido. Padrão é Depends(get_valid_user).
    """

    if not is_bot(user) and not user.is_admin:
        if query.user_id is not None:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Você não tem permissão para consultar "
                "transações de outro usuário.",
            )
        query.user_id = user.id

    return query


async def get_valid_transaction(
    tx_id: int,
    user: User = Depends(get_bot_or_logged_user),
    db: AsyncSession = Depends(get_db),
) -> Transaction:
    """
    Obtém uma transação específica de um usuário.

    Args:
        tx_id (int): ID da transação a ser obtida.
        user (User, optional): Usuário válido. Padrão é Depends(get_valid_user).
        db (AsyncSession, optional): Sessão do banco de dados. Padrão é Depends(get_db).
    """

    if is_bot(user) or user.is_admin:
        return await transaction.get_transaction(db=db, tx_id=tx_id)

    return await transaction.get_user_transaction(
        db=db, user_id=user.id, tx_id=tx_id
    )
