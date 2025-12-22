from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, or_
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from fastapi import Depends, HTTPException, status
from jose.exceptions import JWTError
from dataclasses import dataclass

from app.db.session import get_db
from app.models.user import User
from app.schemas.user import UserCreate, UserUpdate
from app.utils.hashing import hash_password
from app.core.security import decode_access_token


auth_scheme = HTTPBearer()


@dataclass
class Filters:
    phone: str | None = None,
    email: str | None = None,
    is_admin: bool | None = None,
    is_verified: bool | None = None,
    is_active: bool | None = None,


def get_current_user_id(
    token: HTTPAuthorizationCredentials = Depends(auth_scheme)
) -> int:
    """
    Obtém o ID do usuário atual a partir do token de autorização.

    Args:
        token (HTTPAuthorizationCredentials, optional): Credenciais de autorização HTTP. Padrão é Depends(auth_scheme).
    """

    if not token.credentials:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing authorization header")
    
    if token.scheme.lower() != "bearer" or not token.credentials:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid authorization header")
    try:
        payload = decode_access_token(token.credentials)
    except JWTError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
    return int(payload.get("sub"))


async def get_current_user(
    user_id: int = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
) -> User:
    """
    Obtém o usuário atual a partir do ID do usuário.

    Args:
        user_id (int, optional): ID do usuário atual. Padrão é Depends(get_current_user_id).
        db (AsyncSession, optional): Sessão do banco de dados. Padrão é Depends(get_db).
    """

    user = await get_user_by_id(
        user_id=user_id,
        db=db
    )
    return user


async def create_user(
    db: AsyncSession,
    user_in: UserCreate,
    current_user_id: int
) -> User:
    """
    Cria um novo usuário no banco de dados.

    Args:
        db (AsyncSession): Sessão do banco de dados.
        user_in (UserCreate): Dados do usuário a ser criado.

    Returns:
        User: O usuário criado.
    """

    current_user = await get_user_by_id(
        user_id=current_user_id,
        db=db,
    )
    if not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Você não tem permissão para criar usuários."
        )

    user = User(
        name=user_in.name,
        phone=user_in.phone,
        email=user_in.email,
        password_hash=await hash_password(user_in.password) if user_in.password else None,
        expiration=user_in.expiration,
        is_admin=user_in.is_admin,
    )

    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user


async def get_user_by_id(
    user_id: int,
    db: AsyncSession = Depends(get_db),
) -> User | None:
    """
    Obtém um usuário pelo seu ID.

    Args:
        db (AsyncSession): Sessão do banco de dados.
        user_id (int): ID do usuário a ser obtido.
    """

    user = await db.get(User, user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return user


async def get_user_by_email_or_phone(
    db: AsyncSession,
    username: str
) -> User | None:
    """
    Obtém um usuário pelo seu email ou telefone.

    Args:
        db (AsyncSession): Sessão do banco de dados.
        username (str): Email ou telefone do usuário a ser obtido.
    """

    stmt = select(User).where(or_(User.email == username, User.phone == username))
    result = await db.execute(stmt)
    return result.scalars().first()


async def get_users(
    db: AsyncSession,
    filters: Filters,
) -> list[User]:
    """
    Obtém uma lista de usuários com base em filtros opcionais.

    Args:
        db (AsyncSession): Sessão do banco de dados.
        filters (Filters): Filtros para aplicar na consulta.

    Returns:
        list[User]: Lista de usuários que correspondem aos filtros.
    """

    stmt = select(User)

    if filters.phone is not None:
        stmt = stmt.where(User.phone == filters.phone)
    if filters.email is not None:
        stmt = stmt.where(User.email == filters.email)
    if filters.is_admin is not None:
        stmt = stmt.where(User.is_admin == filters.is_admin)
    if filters.is_verified is not None:
        stmt = stmt.where(User.is_verified == filters.is_verified)
    if filters.is_active is not None:
        stmt = stmt.where(User.is_active == filters.is_active)

    result = await db.execute(stmt)
    users = result.scalars().all()

    if not users and (filters.phone or filters.email):
        raise HTTPException(status_code=404, detail="User not found")
    return users



async def delete_user(
    db: AsyncSession,
    user_id: int
) -> bool:
    """
    Deleta um usuário pelo seu ID.

    Args:
        db (AsyncSession): Sessão do banco de dados.
        user_id (int): ID do usuário a ser deletado.
    """

    user = await get_user_by_id(db, user_id)
    if user is None:
        return False
    
    await db.delete(user)
    await db.commit()
    return True


async def update_user(
    user: User,
    user_update: UserUpdate,
    db: AsyncSession,
) -> User:
    """
    Atualiza os dados de um usuário.

    Args:
        user (User): Instância do usuário a ser atualizada.
        user_update (UserUpdate): Dados atualizados do usuário.

    Returns:
        User: O usuário atualizado.
    """

    updated_data = user_update.model_dump(
        exclude_unset=True,
        exclude={'password'},
    )
    for key, value in updated_data.items():
        setattr(user, key, value)

    if user_update.password is not None:
        user.password_hash = await hash_password(user_update.password)

    if user_update.expiration is not None:
        user.expiration = user_update.expiration
    
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user
