from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from sqlalchemy.ext.asyncio import AsyncSession
from jose.exceptions import JWTError

from app.schemas.user import UserRead
from app.db.session import get_db
from app.core.security import decode_access_token
from app.services.user_service import get_user_by_id

router = APIRouter()

auth_scheme = HTTPBearer()


def get_current_user_id(
    token: HTTPAuthorizationCredentials = Depends(auth_scheme)
) -> int:
    """
    Obtém o ID do usuário atual a partir do token de autorização.

    Args:
        token (HTTPAuthorizationCredentials, optional): Credenciais de autorização HTTP. Padrão é Depends(auth_scheme).
    """

    authorization = token.credentials
    if not authorization:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing authorization header")
    scheme, _, token = authorization.partition(" ")
    if scheme.lower() != "bearer" or not token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid authorization header")
    try:
        payload = decode_access_token(token)
    except JWTError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
    return int(payload.get("sub"))


@router.get("/me", response_model=UserRead)
async def read_me(
    user_id: int = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db)
):
    """
    Obtém os dados do usuário atual.

    Args:
        user_id (int, optional): ID do usuário atual. Padrão é Depends(get_current_user_id).
        db (AsyncSession, optional): Sessão do banco de dados. Padrão é Depends(get_db).
    """

    user = await get_user_by_id(db, user_id)
    return user
