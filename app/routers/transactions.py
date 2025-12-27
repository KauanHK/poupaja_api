from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime
from typing import List

from app.models.user import User
from app.schemas.transactions import TransactionCreate, TransactionRead
from app.services.transaction_service import (
    create_transaction,
    get_transactions,
    get_transaction,
    delete_transaction,
    Filters as TransactionsFilters,
)
from app.db.session import get_db
from app.routers.users import get_current_user

router = APIRouter()


@router.post("/", response_model=TransactionRead, status_code=status.HTTP_201_CREATED)
async def create(
    tx_in: TransactionCreate, 
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Cria uma nova transação.

    Args:
        tx_in (TransactionCreate): Dados da transação a ser criada.
        db (AsyncSession, optional): Sessão do banco de dados. Padrão é Depends(get_db).
        user (User, optional): Usuário atual. Padrão é Depends(get_current_user).
    """

    tx = await create_transaction(
        db=db,
        user_id=user.id,
        tx_in=tx_in
    )
    return tx


@router.get("/", response_model=List[TransactionRead])
async def list_transactions(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db), 
    start_date: datetime | None = None,
    end_date: datetime | None = None,
    min_amount: float | None = None,
    max_amount: float | None = None,
    description_contains: str | None = None,
    transaction_type: str | None = None,
    category_id: int | None = None,
):
    """
    Lista uma transação.

    Args:
        db (AsyncSession, optional): Sessão do banco de dados. Padrão é Depends(get_db).
        user_id (int, optional): ID do usuário atual. Padrão é Depends(get_current_user_id).
    """

    return await get_transactions(
        db=db,
        filters=TransactionsFilters(
            user_id=user.id,
            start_date=start_date,
            end_date=end_date,
            min_amount=min_amount,
            max_amount=max_amount,
            description_contains=description_contains,
            transaction_type=transaction_type,
            category_id=category_id,
        )
    )


@router.get("/{tx_id}", response_model=TransactionRead)
async def get_tx(
    tx_id: int, 
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db), 
):
    """
    Lista uma transação específica.

    Args:
        tx_id (int): ID da transação a ser obtida.
        db (AsyncSession, optional): Sessão do banco de dados. Padrão é Depends(get_db).
        user (User, optional): Usuário atual. Padrão é Depends(get_current_user).
    """
    tx = await get_transaction(
        db=db,
        user_id=user.id,
        tx_id=tx_id
    )
    if not tx:
        raise HTTPException(status_code=404, detail="Transaction not found")
    return tx


@router.delete("/{tx_id}")
async def remove_tx(
    tx_id: int, 
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db), 
):
    """
    Remove uma transação específica.

    Args:
        tx_id (int): ID da transação a ser removida.
        db (AsyncSession, optional): Sessão do banco de dados. Padrão é Depends(get_db).
        user (User, optional): Usuário atual. Padrão é Depends(get_current_user).
    """

    success = await delete_transaction(
        db=db,
        user_id=user.id,
        tx_id=tx_id
    )
    if not success:
        raise HTTPException(status_code=404, detail="Transaction not found")
    return {"detail": "deleted"}
