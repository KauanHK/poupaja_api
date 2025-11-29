from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, or_

from app.models.user import User
from app.schemas.user import UserCreate
from app.utils.hashing import hash_password


async def create_user(
    db: AsyncSession,
    user_in: UserCreate
) -> User:
    """
    Cria um novo usuário no banco de dados.

    Args:
        db (AsyncSession): Sessão do banco de dados.
        user_in (UserCreate): Dados do usuário a ser criado.

    Returns:
        User: O usuário criado.
    """

    user = User(
        name=user_in.name,
        phone=user_in.phone,
        email=user_in.email,
        password_hash=hash_password(user_in.password),
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user


async def get_user_by_id(
    db: AsyncSession,
    user_id: int
) -> User | None:
    """
    Obtém um usuário pelo seu ID.

    Args:
        db (AsyncSession): Sessão do banco de dados.
        user_id (int): ID do usuário a ser obtido.
    """

    return await db.get(User, user_id)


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
