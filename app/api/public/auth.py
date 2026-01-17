"""Router para endpoints de autenticação."""

from fastapi import APIRouter

from app.modules.auth.schemas import LoginIn, Token
from app.modules.auth.deps import (
    AuthServiceDep,
)

router = APIRouter()


@router.post("/login", response_model=Token)
async def login(
    payload: LoginIn,
    service: AuthServiceDep,
):
    """Realiza o login de um usuário."""

    return await service.login(username=payload.username, password=payload.password)
