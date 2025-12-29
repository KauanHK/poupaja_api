from fastapi.routing import APIRouter
from fastapi import Depends, status, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime

from app.schemas.scheduled_payments import BotScheduledPaymentCreate
from app.schemas.scheduled_payments import ScheduledPaymentRead
from app.dependencies.bot import get_bot_user
from app.services.scheduled_payment_service import (
    create_scheduled_payment,
    get_scheduled_payments,
    get_and_delete_scheduled_payment,
    Filters as ScheduledPaymentsFilters,
)
from app.db.session import get_db
from app.models.user import User

router = APIRouter()


@router.post('/', status_code=status.HTTP_201_CREATED, response_model=ScheduledPaymentRead)
async def create(
    data: BotScheduledPaymentCreate,
    db: AsyncSession = Depends(get_db),
    bot: User = Depends(get_bot_user)
):

    return await create_scheduled_payment(
        db=db,
        user_id=data.user_id,
        sp_in=data
    )


@router.get("/", response_model=list[ScheduledPaymentRead])
async def list_scheduled_payments(
    bot: User = Depends(get_bot_user),
    db: AsyncSession = Depends(get_db),
    user_id: int = None,
    start_date: datetime | None = None,
    end_date: datetime | None = None,
    min_amount: float | None = None,
    max_amount: float | None = None,
    description_contains: str | None = None,
):

    return await get_scheduled_payments(
        db=db,
        filters=ScheduledPaymentsFilters(
            user_id=user_id,
            start_date=start_date,
            end_date=end_date,
            min_amount=min_amount,
            max_amount=max_amount,
            description_contains=description_contains,
        )
    )


@router.delete("/{sp_id}", status_code=status.HTTP_200_OK)
async def delete(
    sp_id: int,
    user_id: int,
    bot: User = Depends(get_bot_user),
    db: AsyncSession = Depends(get_db),
):
    success = await get_and_delete_scheduled_payment(db, user_id, sp_id)
    if not success:
        raise HTTPException(status_code=404, detail="Transaction not found")
    return {"detail": "Scheduled payment deleted successfully"}
