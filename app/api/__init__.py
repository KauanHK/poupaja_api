"""Pacote de API - contém routers públicos e internos."""

from fastapi import APIRouter

from app.api import public, internal

router = APIRouter()

router.include_router(public.router)
router.include_router(internal.router)

__all__ = [
    "router",
]
