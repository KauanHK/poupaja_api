from pydantic import BaseModel, ConfigDict

from app.schemas.categories import CategoryRead 

from app.core.types.common import (
    Id, 
    Description, 
    DatetimeUTC, 
    MoneyAmount, 
    CreatedAt,
    UpdatedAt
)
from app.models.transaction_type import TransactionType 


class TransactionBase(BaseModel):
    """Campos comuns para criar e ler."""
    
    type: TransactionType
    amount: MoneyAmount
    description: Description | None = None
    transaction_date: DatetimeUTC


class TransactionCreate(TransactionBase):
    """Dados para criar uma transação."""
    
    category_id: Id | None = None


class BotTransactionCreate(TransactionCreate):
    """Transação criada via bot."""
    user_id: Id


class TransactionUpdate(BaseModel):
    """Dados para atualização."""
    
    type: TransactionType | None = None
    amount: MoneyAmount | None = None
    description: Description | None = None
    category_id: Id | None = None
    transaction_date: DatetimeUTC | None = None


class TransactionRead(TransactionBase):
    """Formato de resposta da API."""

    id: Id
    user_id: Id
    category: CategoryRead | None = None
    
    created_at: CreatedAt
    updated_at: UpdatedAt | None = None

    model_config = ConfigDict(from_attributes=True)
