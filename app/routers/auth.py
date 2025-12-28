from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas.user import UserRead, UserCreate, UserUpdate, UserSearchParams
from app.schemas.auth import LoginIn, Token
from app.services import user_service
from app.services.auth_service import login_user
from app.db.session import get_db
from app.models.user import User
from app.dependencies.auth import (
    get_bot_or_current_user,
    get_bot_or_current_admin_user,
)

router = APIRouter()


@router.post("/register", response_model=UserRead)
async def register(
    user_in: UserCreate,
    user: User = Depends(get_bot_or_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Registra um usuário.

    Args:
        user_in (UserCreate): Dados do usuário a ser registrado.
        db (AsyncSession, optional): Sessão do banco de dados. Padrão é Depends(get_db).
    """

    return await user_service.create_user(db, user_in, user)


@router.post("/login", response_model=Token)
async def login(
    payload: LoginIn,
    db: AsyncSession = Depends(get_db),
):
    """
    Realiza o login de um usuário.

    Args:
        payload (LoginIn): Dados de login do usuário.
        db (AsyncSession, optional): Sessão do banco de dados. Padrão é Depends(get_db).
    """

    return await login_user(
        db=db,
        username=payload.username,
        password=payload.password
    )


@router.get('/', response_model=list[UserRead])
async def list_users(
    user: User = Depends(get_bot_or_current_admin_user),
    db: AsyncSession = Depends(get_db),
    phone: str | None = None,
    email: str | None = None,
    is_admin: bool | None = None,
    is_verified: bool | None = None,
    is_active: bool | None = None,
):
    """
    Lista todos os usuários.

    Args:
        db (AsyncSession, optional): Sessão do banco de dados. Padrão é Depends(get_db).
    """
    
    return await user_service.get_users(
        db=db,
        filters=user_service.Filters(
            phone=phone,
            email=email,
            is_admin=is_admin,
            is_verified=is_verified,
            is_active=is_active,
        )
    )


@router.get('/find', response_model=UserRead)
async def find_user(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_bot_or_current_admin_user),
    query: UserSearchParams = Depends(),
):
    """
    Encontra um usuário por telefone ou email.

    Args:
        db (AsyncSession, optional): Sessão do banco de dados. Padrão é Depends(get_db).
    """

    return await user_service.get_user_by_query(
        db=db,
        query=query,
    )


@router.get('/{user_id}', response_model=UserRead)
async def get_user_by_id(
    user_id: int,
    user: User = Depends(get_bot_or_current_admin_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Obtém os dados de um usuário pelo ID.

    Args:
        user_id (int): ID do usuário.
        db (AsyncSession, optional): Sessão do banco de dados. Padrão é Depends(get_db).
    """
    return await user_service.get_user(
        db=db,
        user_id=user_id,
    )


@router.delete('/{user_id}', status_code=status.HTTP_200_OK)
async def delete(
    user_id: int,
    user: User = Depends(get_bot_or_current_admin_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Deleta um usuário pelo ID.

    Args:
        user_id (int): ID do usuário a ser deletado.
        db (AsyncSession, optional): Sessão do banco de dados. Padrão é Depends(get_db).
        current_user_id (int, optional): ID do usuário atual. Padrão é Depends(get_current_user_id).
    """

    await user_service.delete_user(
        db=db,
        user_id=user_id,
    )
    return {"detail": "User deleted successfully"}


@router.put('/{user_id}', response_model=UserRead)
async def update(
    user_update: UserUpdate,
    user: User = Depends(get_bot_or_current_admin_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Atualiza os dados de um usuário pelo ID.

    Args:
        user_id (int): ID do usuário a ser atualizado.
    """

    return await user_service.update_user(
        user=user,
        user_update=user_update,
        db=db,
    )
