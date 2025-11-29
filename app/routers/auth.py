from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.schemas.user import UserCreate, UserRead
from app.schemas.auth import LoginIn, Token
from app.services.user_service import create_user, get_user_by_email_or_phone
from app.services.auth_service import login_user
from app.db.session import get_db

router = APIRouter()


@router.post("/register", response_model=UserRead)
def register(user_in: UserCreate, db: Session = Depends(get_db)):
    existing = get_user_by_email_or_phone(db, user_in.email or user_in.phone)
    if existing:
        raise HTTPException(status_code=400, detail="User already exists")
    try:
        user = create_user(db, user_in)
    except ValueError as ve:
        # return a clear client error when hashing/validation fails
        raise HTTPException(status_code=400, detail=str(ve))
    return user


@router.post("/login", response_model=Token)
def login(payload: LoginIn, db: Session = Depends(get_db)):
    result = login_user(db, payload.username, payload.password)
    if not result:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    return result
