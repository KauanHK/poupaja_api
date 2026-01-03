from fastapi import APIRouter

from app.schemas.user import UserRead, UserCreate
from app.schemas.auth import LoginIn, Token
from app.dependencies.services import AuthServiceDep, BotAdminAuthServiceDep

router = APIRouter()


@router.post("/register", response_model=UserRead, status_code=201)
async def register(
    user_in: UserCreate,
    service: BotAdminAuthServiceDep,
):
    """Registra um usuário."""

    return await service.register(data=user_in)


@router.post("/login", response_model=Token)
async def login(
    payload: LoginIn,
    service: AuthServiceDep,
):
    """Realiza o login de um usuário."""

    return await service.login(
        username=payload.username,
        password=payload.password
    )
