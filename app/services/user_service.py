from sqlalchemy.orm import Session
from typing import Optional

from app.models.user import User
from app.schemas.user import UserCreate
from app.utils.hashing import hash_password


def create_user(db: Session, user_in: UserCreate) -> User:
    user = User(
        name=user_in.name,
        phone=user_in.phone,
        email=user_in.email,
        password_hash=hash_password(user_in.password),
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def get_user_by_id(db: Session, user_id: int) -> Optional[User]:
    return db.get(User, user_id)


def get_user_by_email_or_phone(db: Session, username: str) -> Optional[User]:
    return db.query(User).filter((User.email == username) | (User.phone == username)).first()
