"""Tipos e enums compartilhados entre módulos."""

from enum import Enum


class TransactionType(str, Enum):
    """Tipo de transação: receita ou despesa."""

    INCOME = "income"
    EXPENSE = "expense"
