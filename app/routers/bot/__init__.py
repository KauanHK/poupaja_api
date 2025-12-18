from fastapi import APIRouter
from . import (
    transactions,
)

router = APIRouter()
router.include_router(transactions.router, prefix='/transactions')

__all__ = [
    'router',
]
