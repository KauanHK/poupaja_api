from fastapi import APIRouter
from . import (
    transactions,
    scheduled_payments,
    auth,
)

router = APIRouter()
router.include_router(transactions.router, prefix='/transactions', tags=['bot-transactions'])
router.include_router(scheduled_payments.router, prefix='/scheduled_payments', tags=['bot-scheduled_payments'])
router.include_router(auth.router, prefix='/auth', tags=['bot-auth'])

__all__ = [
    'router',
]
