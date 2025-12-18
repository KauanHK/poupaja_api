from app.core.types.common import Id
from app.schemas.transactions import TransactionCreate


class BotTransactionCreate(TransactionCreate):
    """Transação criada via bot."""
    user_id: Id
