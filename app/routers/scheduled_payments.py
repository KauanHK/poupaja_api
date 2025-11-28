from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.schemas.scheduled_payments import ScheduledPaymentCreate, ScheduledPaymentRead
from app.db.session import get_db
from app.routers.users import get_current_user_id
from app.models.scheduled_payments import ScheduledPayment

router = APIRouter()


@router.post("/", response_model=ScheduledPaymentRead, status_code=status.HTTP_201_CREATED)
def create(sp_in: ScheduledPaymentCreate, db: Session = Depends(get_db), user_id: int = Depends(get_current_user_id)):
    sp = ScheduledPayment(
        user_id=user_id,
        amount=sp_in.amount,
        description=sp_in.description,
        due_date=sp_in.due_date,
    )
    db.add(sp)
    db.commit()
    db.refresh(sp)
    return sp


@router.get("/", response_model=List[ScheduledPaymentRead])
def list_sp(db: Session = Depends(get_db), user_id: int = Depends(get_current_user_id)):
    return db.query(ScheduledPayment).filter(ScheduledPayment.user_id == user_id).all()


@router.get("/{sp_id}", response_model=ScheduledPaymentRead)
def get_sp(sp_id: int, db: Session = Depends(get_db), user_id: int = Depends(get_current_user_id)):
    sp = db.query(ScheduledPayment).filter(ScheduledPayment.user_id == user_id, ScheduledPayment.id == sp_id).first()
    if not sp:
        raise HTTPException(status_code=404, detail="Scheduled payment not found")
    return sp


@router.delete("/{sp_id}")
def delete_sp(sp_id: int, db: Session = Depends(get_db), user_id: int = Depends(get_current_user_id)):
    sp = db.query(ScheduledPayment).filter(ScheduledPayment.user_id == user_id, ScheduledPayment.id == sp_id).first()
    if not sp:
        raise HTTPException(status_code=404, detail="Scheduled payment not found")
    db.delete(sp)
    db.commit()
    return {"detail": "deleted"}
