"""Pacote de API - contém routers públicos e internos."""

from fastapi import APIRouter

from app.api import public, internal

router = APIRouter()

router.include_router(public.router)
router.include_router(internal.router)

if hasattr(public, "legacy_router"):
    router.include_router(public.legacy_router)

if hasattr(internal, "legacy_router"):
    router.include_router(internal.legacy_router)

__all__ = [
    "router",
]
