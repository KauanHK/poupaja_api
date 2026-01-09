from fastapi import APIRouter
from . import (
    auth,
    categories,
    scheduled_payments,
    transactions,
    users,
    payments,
    payment_reminders,
)

router = APIRouter()
router.include_router(auth.router, prefix="/auth", tags=["auth"])
router.include_router(users.router, prefix="/users", tags=["users"])
router.include_router(categories.router, prefix="/categories", tags=["categories"])
router.include_router(
    transactions.router, prefix="/transactions", tags=["transactions"]
)
router.include_router(
    scheduled_payments.router, prefix="/scheduled-payments", tags=["scheduled_payments"]
)
router.include_router(payments.router, prefix="/payments", tags=["payments"])
router.include_router(
    payment_reminders.router, prefix="/payment-reminders", tags=["payment_reminders"]
)

__all__ = [
    "router",
]
