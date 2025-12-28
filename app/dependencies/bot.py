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
    x_bot_secret: str = Header(None),
    db: AsyncSession = Depends(get_db),
) -> User | None:
    
    if x_bot_secret != settings.BOT_API_SECRET:
        return None
    return await db.get(User, 1)


async def get_bot_user_required(
    bot_user: User = Depends(get_bot_user),
) -> User:
    """Verifica se a requisição vem do Bot autorizado."""
    
    if bot_user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Unauthorized bot",
        )
    return bot_user
