from fastapi.routing import APIRouter
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import Depends, status

from app.schemas.bot import BotTransactionCreate
from app.services.auth_service import verify_bot_access
from app.services.transaction_service import create_transaction
from app.db.session import get_db

router = APIRouter()


@router.post("/", status_code=201)
async def create(
    data: BotTransactionCreate,
    db: AsyncSession = Depends(get_db),
    _: None = Depends(verify_bot_access)
):
    
    return await create_transaction(db, data.user_id, data)
