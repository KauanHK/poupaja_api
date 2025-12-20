from fastapi import APIRouter
from . import (
    transactions,
    scheduled_payments,
)

router = APIRouter()
router.include_router(transactions.router, prefix='/transactions', tags=['bot-transactions'])
router.include_router(scheduled_payments.router, prefix='/scheduled_payments', tags=['bot-scheduled_payments'])

__all__ = [
    'router',
]
