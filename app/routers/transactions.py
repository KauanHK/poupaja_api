from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

from app.schemas.transactions import TransactionCreate, TransactionRead
from app.services.transaction_service import (
    create_transaction,
    get_transactions_for_user,
    get_transaction,
    delete_transaction,
)
from app.db.session import get_db
from app.routers.users import get_current_user_id

router = APIRouter()


@router.post("/", response_model=TransactionRead, status_code=status.HTTP_201_CREATED)
async def create(
    tx_in: TransactionCreate, 
    db: AsyncSession = Depends(get_db), 
    user_id: int = Depends(get_current_user_id)
):
    """
    Cria uma nova transação.

    Args:
        tx_in (TransactionCreate): Dados da transação a ser criada.
        db (AsyncSession, optional): Sessão do banco de dados. Padrão é Depends(get_db).
        user_id (int, optional): ID do usuário atual. Padrão é Depends(get_current_user_id).
    """

    tx = await create_transaction(db, user_id, tx_in)
    return tx


@router.get("/", response_model=List[TransactionRead])
async def list_transactions(
    db: AsyncSession = Depends(get_db), 
    user_id: int = Depends(get_current_user_id)
):
    """
    Lista uma transação.

    Args:
        db (AsyncSession, optional): Sessão do banco de dados. Padrão é Depends(get_db).
        user_id (int, optional): ID do usuário atual. Padrão é Depends(get_current_user_id).
    """

    return await get_transactions_for_user(db, user_id)


@router.get("/{tx_id}", response_model=TransactionRead)
async def get_tx(
    tx_id: int, 
    db: AsyncSession = Depends(get_db), 
    user_id: int = Depends(get_current_user_id)
):
    """
    Lista uma transação específica.

    Args:
        tx_id (int): ID da transação a ser obtida.
        db (AsyncSession, optional): Sessão do banco de dados. Padrão é Depends(get_db).
        user_id (int, optional): ID do usuário atual. Padrão é Depends(get_current_user_id).
    """
    tx = await get_transaction(db, user_id, tx_id)
    if not tx:
        raise HTTPException(status_code=404, detail="Transaction not found")
    return tx


@router.delete("/{tx_id}")
async def remove_tx(
    tx_id: int, 
    db: AsyncSession = Depends(get_db), 
    user_id: int = Depends(get_current_user_id)
):
    """
    Remove uma transação específica.

    Args:
        tx_id (int): ID da transação a ser removida.
        db (AsyncSession, optional): Sessão do banco de dados. Padrão é Depends(get_db).
        user_id (int, optional): ID do usuário atual. Padrão é Depends(get_current_user_id).
    """
    
    success = await delete_transaction(db, user_id, tx_id)
    if not success:
        raise HTTPException(status_code=404, detail="Transaction not found")
    return {"detail": "deleted"}
