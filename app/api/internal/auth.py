from fastapi import APIRouter

from app.modules.auth.deps import AuthServiceDep
from app.modules.users.schemas import UserRead, UserCreate

router = APIRouter()


@router.post("/register", response_model=UserRead, status_code=201)
async def register(
    user_in: UserCreate,
    service: AuthServiceDep,
):
    """Registra um usuário."""

    return await service.register(data=user_in)
