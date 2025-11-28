from sqlalchemy.orm import Session
from datetime import datetime

from app.services.user_service import get_user_by_email_or_phone
from app.utils.hashing import verify_password
from app.core.security import create_access_token


def authenticate_user(db: Session, username: str, password: str):
    user = get_user_by_email_or_phone(db, username)
    if not user:
        return None
    if not verify_password(password, user.password_hash):
        return None
    return user


def login_user(db: Session, username: str, password: str):
    user = authenticate_user(db, username, password)
    if not user:
        return None

    token = create_access_token(subject=user.id)
    return {"access_token": token, "token_type": "bearer", "user_id": user.id}
