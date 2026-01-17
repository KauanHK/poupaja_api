from fastapi import APIRouter


@router.post("/register", response_model=UserRead, status_code=201)
async def register(
    user_in: UserCreate,
    service: AuthServiceBotOrAdminDep,
):
    """Registra um usuário."""

    return await service.register(data=user_in)
