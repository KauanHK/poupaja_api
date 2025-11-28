from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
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
def create(tx_in: TransactionCreate, db: Session = Depends(get_db), user_id: int = Depends(get_current_user_id)):
    tx = create_transaction(db, user_id, tx_in)
    return tx


@router.get("/", response_model=List[TransactionRead])
def list_transactions(db: Session = Depends(get_db), user_id: int = Depends(get_current_user_id)):
    return get_transactions_for_user(db, user_id)


@router.get("/{tx_id}", response_model=TransactionRead)
def get_tx(tx_id: int, db: Session = Depends(get_db), user_id: int = Depends(get_current_user_id)):
    tx = get_transaction(db, user_id, tx_id)
    if not tx:
        raise HTTPException(status_code=404, detail="Transaction not found")
    return tx


@router.delete("/{tx_id}")
def remove_tx(tx_id: int, db: Session = Depends(get_db), user_id: int = Depends(get_current_user_id)):
    success = delete_transaction(db, user_id, tx_id)
    if not success:
        raise HTTPException(status_code=404, detail="Transaction not found")
    return {"detail": "deleted"}
