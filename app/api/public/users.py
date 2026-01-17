"""Router para endpoints de usuários."""

from fastapi import APIRouter, Depends, status

from app.modules.users.model import User
from app.modules.users.schemas import (
    UserRead,
    UserUpdate,
    UserSearchParams,
    QueryUsers,
    UserPaginated,
)
from app.modules.users.deps import UserByIDInQueryDep
from app.modules.auth.deps import (
    BotOrAdminUserDep,
    LoggedUserRequiredDep,
    UserServiceBotOrAdminDep,
)

router = APIRouter()


@router.get("/me", response_model=UserRead)
async def read_me(
    user: LoggedUserRequiredDep,
):
    """
    Obtém os dados do usuário atual.

    Args:
        user (User, optional): Usuário atual. Padrão é Depends(get_current_user).
        db (AsyncSession, optional): Sessão do banco de dados. Padrão é Depends(get_db).
    """

    return user
