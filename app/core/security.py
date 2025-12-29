from datetime import datetime, timedelta, timezone
from typing import Any

from jose import jwt

from app.core.config import settings


def create_access_token(subject: str | int, expires_delta: int | None = None) -> str:
    """
    Cria um token JWT com a expiração informada.

    Args:
        subject (str | int):
            O assunto do token (normalmente o ID do usuário).
        expires_delta (int | None, optional):
            Tempo em minutos para expiração do token. Padrão é None.
            Se None, usará o valor padrão definido nas configurações.
    Returns:
        str: O token JWT gerado.
    """

    if expires_delta is None:
        expires_delta = settings.ACCESS_TOKEN_EXPIRE_MINUTES

    expire = datetime.now(timezone.utc) + timedelta(minutes=expires_delta)
    to_encode: dict[str, Any] = {"exp": expire, "sub": str(subject)}
    encoded_jwt = jwt.encode(
        to_encode, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM
    )
    return encoded_jwt


def decode_access_token(token: str) -> dict[str, Any]:
    """
    Decodifica um token JWT e retorna seu conteúdo.

    Args:
        token (str): Um token JWT válido.

    Returns:
        Dict: O payload decodificado do token.

    Raises:
        JWTError: Se a assinatura é inválida de alguma forma.
        ExpiredSignatureError: Se a assinatura expirou.
        JWTClaimsError: Se alguma reivindicação é inválida de alguma forma.
    """

    return jwt.decode(
        token, settings.JWT_SECRET_KEY, algorithms=[settings.JWT_ALGORITHM]
    )
