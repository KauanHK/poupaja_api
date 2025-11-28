from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.schemas.user import UserRead
from app.db.session import get_db
from app.core.security import decode_access_token
from app.services.user_service import get_user_by_id
from fastapi import Header, HTTPException, status

router = APIRouter()


def get_current_user_id(authorization: str | None = Header(None)) -> int:
    if not authorization:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing authorization header")
    scheme, _, token = authorization.partition(" ")
    if scheme.lower() != "bearer" or not token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid authorization header")
    payload = decode_access_token(token)
    return int(payload.get("sub"))


@router.get("/me", response_model=UserRead)
def read_me(user_id: int = Depends(get_current_user_id), db: Session = Depends(get_db)):
    user = get_user_by_id(db, user_id)
    return user
