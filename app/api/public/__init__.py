from fastapi import APIRouter

from app.api.public import auth
from app.api.public import categories
from app.api.public import media
from app.api.public import scheduled_payments
from app.api.public import transactions
from app.api.public import users
from app.modules.auth.deps import LoginRequired, RequireAdminUser

router = APIRouter(
    prefix="/public",
)

router.include_router(
    auth.router,
    prefix="/auth",
    tags=["Auth"],
)

login_required_router = APIRouter(
    dependencies=[LoginRequired],
)

login_required_router.include_router(
    categories.router,
    prefix="/categories",
    tags=["Categories"],
)

login_required_router.include_router(
    scheduled_payments.router,
    prefix="/scheduled-payments",
    tags=["Scheduled Payments"],
)

login_required_router.include_router(
    media.router,
    prefix="/media",
    tags=["Media"],
)

login_required_router.include_router(
    transactions.router,
    prefix="/transactions",
    tags=["Transactions"],
)

login_required_router.include_router(
    users.router,
    prefix="/users",
    tags=["Users"],
)

router.include_router(login_required_router)

legacy_router = APIRouter(
    deprecated=True,
    dependencies=[RequireAdminUser],
)
legacy_router.include_router(
    router=auth.router,
    prefix="/auth",
    tags=["Auth"],
)
legacy_router.include_router(login_required_router)

__all__ = ["router", "legacy_router"]
