from fastapi import APIRouter

from app.api.internal import auth
from app.api.internal import cakto
from app.api.internal import categories
from app.api.internal import users
from app.modules.auth.deps import RequireAdminUser


def include_routers(router: APIRouter) -> None:
    """Include all internal routers."""

    router.include_router(
        auth.router,
        prefix="/auth",
        tags=["Auth"],
    )

    router.include_router(
        cakto.router,
        prefix="/cakto",
        tags=["Cakto"],
    )

    router.include_router(
        categories.router,
        prefix="/categories",
        tags=["Categories"],
    )

    router.include_router(
        users.router,
        prefix="/users",
        tags=["Users"],
    )


router = APIRouter(
    prefix="/internal",
    dependencies=[RequireAdminUser],
)
legacy_router = APIRouter(
    dependencies=[RequireAdminUser],
    deprecated=True,
)

include_routers(router)
include_routers(legacy_router)

__all__ = [
    "router",
    "legacy_router",
]
