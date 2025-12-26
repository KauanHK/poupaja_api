from fastapi import APIRouter
from . import (
    transactions,
    scheduled_payments,
    auth,
    users,
    categories,
)

router = APIRouter()
router.include_router(transactions.router, prefix='/transactions', tags=['bot-transactions'])
router.include_router(scheduled_payments.router, prefix='/scheduled_payments', tags=['bot-scheduled_payments'])
router.include_router(auth.router, prefix='/auth', tags=['bot-auth'])
router.include_router(users.router, prefix='/users', tags=['bot-users'])
router.include_router(categories.router, prefix='/categories', tags=['bot-categories'])

__all__ = [
    'router',
]
