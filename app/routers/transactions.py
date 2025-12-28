from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime
from typing import List

from app.models.user import User
from app.models.transactions import Transaction
from app.schemas.transactions import (
    TransactionCreate,
    TransactionRead,
    QueryTransactions,
)
from app.services.transaction_service import (
    create_transaction,
    get_transactions,
    get_user_transaction,
    get_and_delete_transaction,
    delete_transaction,
)
from app.db.session import get_db
from app.dependencies.auth import get_bot_or_logged_user
from app.dependencies.transactions import (
    transaction_create_valid_user_id,
    query_transactions,
    get_valid_transaction,
)

router = APIRouter()


@router.get("/", response_model=List[TransactionRead])
async def list_transactions(
    db: AsyncSession = Depends(get_db), 
    query: QueryTransactions = Depends(query_transactions),
):
    """
    Lista uma transação.

    Args:
        db (AsyncSession, optional): Sessão do banco de dados. Padrão é Depends(get_db).
        user_id (int, optional): ID do usuário atual. Padrão é Depends(get_current_user_id).
    """

    return await get_transactions(
        db=db,
        filters=query
    )


@router.post("/", response_model=TransactionRead, status_code=status.HTTP_201_CREATED)
async def create(
    tx_in: TransactionCreate = Depends(transaction_create_valid_user_id), 
    db: AsyncSession = Depends(get_db),
):
    """
    Cria uma nova transação.

    Args:
        tx_in (TransactionCreate): Dados da transação a ser criada.
        db (AsyncSession, optional): Sessão do banco de dados. Padrão é Depends(get_db).
        user (User, optional): Usuário atual. Padrão é Depends(get_current_user).
    """

    return await create_transaction(
        db=db,
        tx_in=tx_in,
    )


@router.get("/{tx_id}", response_model=TransactionRead)
async def get_tx(
    transaction: Transaction = Depends(get_valid_transaction),
):
    """
    Lista uma transação específica.

    Args:
        tx_id (int): ID da transação a ser obtida.
        db (AsyncSession, optional): Sessão do banco de dados. Padrão é Depends(get_db).
        user (User, optional): Usuário atual. Padrão é Depends(get_current_user).
    """

    return transaction


@router.delete("/{tx_id}")
async def remove_tx(
    transaction: Transaction = Depends(get_valid_transaction),
    db: AsyncSession = Depends(get_db),
):
    """
    Remove uma transação específica.

    Args:
        tx_id (int): ID da transação a ser removida.
        db (AsyncSession, optional): Sessão do banco de dados. Padrão é Depends(get_db).
        user (User, optional): Usuário atual. Padrão é Depends(get_current_user).
    """

    await delete_transaction(
        db=db,
        transaction=transaction
    )
    return {"detail": "deleted"}
