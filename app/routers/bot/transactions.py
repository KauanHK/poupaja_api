from fastapi.routing import APIRouter
from fastapi import Depends, status, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime

from app.schemas.transactions import BotTransactionCreate
from app.schemas.transactions import TransactionRead
from app.services.auth_service import verify_bot_access
from app.services.transaction_service import (
    create_transaction,
    get_transactions,
    delete_transaction,
    Filters as TransactionsFilters
)
from app.db.session import get_db

router = APIRouter()


@router.post('/', status_code=status.HTTP_201_CREATED, response_model=TransactionRead)
async def create(
    data: BotTransactionCreate,
    db: AsyncSession = Depends(get_db),
    _: None = Depends(verify_bot_access)
):
    
    return await create_transaction(
        db=db,
        user_id=data.user_id,
        tx_in=data
    )


@router.get("/", response_model=list[TransactionRead])
async def list_transactions(
    db: AsyncSession = Depends(get_db),
    _: None = Depends(verify_bot_access),
    user_id: int = None,
    start_date: datetime | None = None,
    end_date: datetime | None = None,
    min_amount: float | None = None,
    max_amount: float | None = None,
    description_contains: str | None = None,
    transaction_type: str | None = None,
    category_id: int | None = None,
):

    return await get_transactions(
        db=db,
        filters=TransactionsFilters(
            user_id=user_id,
            start_date=start_date,
            end_date=end_date,
            min_amount=min_amount,
            max_amount=max_amount,
            description_contains=description_contains,
            transaction_type=transaction_type,
            category_id=category_id,
        )
    )


@router.delete("/{tx_id}", status_code=status.HTTP_200_OK)
async def delete(
    tx_id: int,
    user_id: int,
    db: AsyncSession = Depends(get_db),
    _: None = Depends(verify_bot_access),
):
    success = await delete_transaction(db, user_id, tx_id)
    if not success:
        raise HTTPException(status_code=404, detail="Transaction not found")
    return {"detail": "Transaction deleted successfully"}