from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, or_
from typing import Optional

from app.models.user import User
from app.schemas.user import UserCreate
from app.utils.hashing import hash_password


async def create_user(db: AsyncSession, user_in: UserCreate) -> User:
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


async def get_user_by_id(db: AsyncSession, user_id: int) -> Optional[User]:
    return await db.get(User, user_id)


async def get_user_by_email_or_phone(db: AsyncSession, username: str) -> Optional[User]:
    stmt = select(User).where(or_(User.email == username, User.phone == username))
    result = await db.execute(stmt)
    return result.scalars().first()
