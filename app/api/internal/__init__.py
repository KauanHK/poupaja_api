from fastapi import APIRouter

from app.api.internal import auth
from app.api.internal import categories
from app.api.internal import payments
from app.api.internal import users
from app.api.internal import webhook_events
from app.modules.auth.deps import RequireAdminUser

router = APIRouter(
    prefix="/internal",
    dependencies=[RequireAdminUser],
)

router.include_router(
    auth.router,
    prefix="/auth",
    tags=["Auth"],
)

router.include_router(
    categories.router,
    prefix="/categories",
    tags=["Categories"],
)

router.include_router(
    payments.router,
    prefix="/payments",
    tags=["Payments"],
)

router.include_router(
    users.router,
    prefix="/users",
    tags=["Users"],
)

router.include_router(
    webhook_events.router,
    prefix="/webhook-events",
    tags=["Webhook Events"],
)

__all__ = [
    "router",
]
