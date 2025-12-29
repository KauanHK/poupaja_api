"""Dependências para injeção de services e repositories."""

from typing import Annotated
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.repositories.transaction import TransactionRepository
from app.services.transaction import TransactionService

DBSession = Annotated[AsyncSession, Depends(get_db)]


def get_transaction_repository(db: DBSession) -> TransactionRepository:
    """Factory para criar TransactionRepository."""
    return TransactionRepository(db)


def get_transaction_service(
    transaction_repo: TransactionRepository = Depends(get_transaction_repository),
) -> TransactionService:
    """Factory para criar TransactionService."""
    return TransactionService(transaction_repo)


TransactionServiceDep = Annotated[
    TransactionService,
    Depends(get_transaction_service)
]
