from fastapi import APIRouter

from app.users.schemas import UserRead, UserCreate
from app.auth.schemas import LoginIn, Token
from app.auth.deps import (
    AuthServiceDep,
    AuthServiceBotOrAdminDep,
)

router = APIRouter()


@router.post("/login", response_model=Token)
async def login(
    payload: LoginIn,
    service: AuthServiceDep,
):
    """Realiza o login de um usuário."""

    return await service.login(username=payload.username, password=payload.password)
