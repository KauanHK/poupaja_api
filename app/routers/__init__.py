from fastapi import APIRouter
from . import (
    auth,
    bot,
    categories,
    # scheduled_payments,
    transactions,
    users,
)

router = APIRouter()
router.include_router(auth.router, prefix='/auth', tags=['auth'])
router.include_router(users.router, prefix='/users', tags=['users'])
router.include_router(bot.router, prefix='/bot', tags=['bot'])
router.include_router(categories.router, prefix='/categories', tags=['categories'])
router.include_router(transactions.router, prefix='/transactions', tags=['transactions'])
# router.include_router(scheduled_payments.router, prefix='/scheduled-payments', tags=['scheduled_payments'])

__all__ = [
    'router',
]
