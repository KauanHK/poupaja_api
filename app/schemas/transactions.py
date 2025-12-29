"""Schemas Pydantic para transações."""

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.categories import CategoryRead
from app.core.types.common import (
    Id,
    Description,
    DatetimeUTC,
    MoneyAmount,
    CreatedAt,
    UpdatedAt,
)
from app.models.transaction_type import TransactionType


class TransactionBase(BaseModel):
    """Campos comuns para criar e ler."""

    user_id: Id | None = None
    type: TransactionType
    amount: MoneyAmount
    description: Description | None = None
    transaction_date: DatetimeUTC


class TransactionCreate(TransactionBase):
    """Dados para criar uma transação."""

    category_id: Id | None = None


class TransactionUpdate(BaseModel):
    """Dados para atualização parcial."""

    type: TransactionType | None = None
    amount: MoneyAmount | None = None
    description: Description | None = None
    category_id: Id | None = None
    transaction_date: DatetimeUTC | None = None


class QueryTransactions(BaseModel):
    """Filtros para consulta de transações."""

    start_id: Id | None = None

    user_id: Id | None = None
    start_date: DatetimeUTC | None = None
    end_date: DatetimeUTC | None = None
    min_amount: MoneyAmount | None = None
    max_amount: MoneyAmount | None = None
    description_contains: Description | None = None
    transaction_type: TransactionType | None = None
    category_id: Id | None = None


class TransactionRead(TransactionBase):
    """Formato de resposta da API com todos os campos."""

    id: Id
    category: CategoryRead | None = None
    created_at: CreatedAt
    updated_at: UpdatedAt | None = None

    model_config = ConfigDict(from_attributes=True)


class TransactionSummary(BaseModel):
    """Schema para resumo financeiro."""

    total_income: MoneyAmount
    total_expense: MoneyAmount
    balance: MoneyAmount

    @property
    def is_positive(self) -> bool:
        """Indica se o saldo é positivo."""
        return self.balance >= 0

    model_config = ConfigDict(from_attributes=True)


class CursorPaginatedTransactions(BaseModel):
    """Paginação baseada em cursor."""

    items: list[TransactionRead]
    next_cursor: int | None = None
    has_more: bool = False
