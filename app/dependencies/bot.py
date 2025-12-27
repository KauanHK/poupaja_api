from fastapi import (
    Header,
    HTTPException,
    status,
    Depends,
)
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.models.user import User
from app.core.config import settings


async def get_bot_user(
    x_bot_secret: str = Header(...),
    db: AsyncSession = Depends(get_db),
) -> User:
    """Verifica se a requisição vem do Bot autorizado."""
    
    if x_bot_secret != settings.BOT_API_SECRET:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid Bot Secret"
        )
    
    return await db.get(User, 1)
