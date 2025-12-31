from dataclasses import dataclass

from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.models.user import User
from app.schemas.user import QueryUsers, UserCreate, UserUpdate, UserSearchParams
from app.utils.hashing import hash_password
from app.core.exceptions import (
    UserNotFound,
    UserAlreadyExists,
    ForbiddenAction,
)


@dataclass
class Filters:
    phone: str | None = (None,)
    email: str | None = (None,)
    is_admin: bool | None = (None,)
    is_verified: bool | None = (None,)
    is_active: bool | None = (None,)


async def get_user(
    db: AsyncSession,
    user_id: int,
) -> User | None:
    """
    Obtém um usuário pelo seu ID.

    Args:
        db (AsyncSession): Sessão do banco de dados.
        user_id (int): ID do usuário a ser obtido.
    """

    user = await db.get(User, user_id)
    if user is None:
        raise UserNotFound("User not found")
    return user


async def create_user(
    db: AsyncSession, user_in: UserCreate, current_user: User
) -> User:
    """
    Cria um novo usuário no banco de dados.

    Args:
        db (AsyncSession): Sessão do banco de dados.
        user_in (UserCreate): Dados do usuário a ser criado.

    Returns:
        User: O usuário criado.
    """

    if not current_user.is_admin:
        raise ForbiddenAction("Only admins can create new users")

    user = User(
        name=user_in.name,
        phone=user_in.phone,
        email=user_in.email,
        password_hash=(
            await hash_password(user_in.password) if user_in.password else None
        ),
        expiration=user_in.expiration,
        is_admin=user_in.is_admin,
        is_premium=user_in.is_premium,
    )

    db.add(user)
    try:
        await db.commit()
    except IntegrityError as exc:
        await db.rollback()
        raise UserAlreadyExists(
            "User with given email or phone already exists"
        ) from exc

    await db.refresh(user)
    return user


async def get_user_by_query(
    db: AsyncSession,
    query: UserSearchParams | None = None,
    phone: str | None = None,
    email: str | None = None,
) -> User | None:
    """
    Obtém um usuário pelo seu email ou telefone.

    Args:
        db (AsyncSession): Sessão do banco de dados.
        username (str): Email ou telefone do usuário a ser obtido.
    """

    if query is None:
        query = UserSearchParams(phone=phone, email=email)

    stmt = select(User).where(
        *(getattr(User, k) == v for k, v in query.model_dump(exclude_none=True).items())
    )

    result = await db.execute(stmt)
    user = result.scalars().first()
    if user is None:
        raise UserNotFound("User not found")
    return user


async def get_users(
    db: AsyncSession,
    filters: QueryUsers,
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


async def delete_user(db: AsyncSession, user_id: int) -> bool:
    """
    Deleta um usuário pelo seu ID.

    Args:
        db (AsyncSession): Sessão do banco de dados.
        user_id (int): ID do usuário a ser deletado.
    """

    user = await get_user(db, user_id)
    if user is None:
        raise UserNotFound("User not found")

    await db.delete(user)
    await db.commit()
    return True


async def update_user(
    db: AsyncSession,
    user: User,
    user_update: UserUpdate,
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
        exclude={"password"},
    )

    for key, value in updated_data.items():
        setattr(user, key, value)

    if user_update.password is not None:
        user.password_hash = await hash_password(user_update.password)

    db.add(user)

    try:
        await db.commit()
    except IntegrityError as exc:
        await db.rollback()
        raise UserAlreadyExists(
            "User with given email or phone already exists"
        ) from exc

    await db.refresh(user)
    return user
