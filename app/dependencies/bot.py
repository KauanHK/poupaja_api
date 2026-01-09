from typing import Annotated


from fastapi import (
    HTTPException,
    status,
    Depends,
    Header,
)

from app.models.users import User
from app.core.config import settings
from app.dependencies.db import DBSession


async def get_bot_user(
    db: DBSession,
    x_bot_secret: str = Header(None),
) -> User | None:

    if x_bot_secret is None or x_bot_secret != settings.BOT_API_SECRET:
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


BotUserDep = Annotated[User, Depends(get_bot_user)]
BotUserRequiredDep = Annotated[User, Depends(get_bot_user_required)]
