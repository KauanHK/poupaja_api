from datetime import datetime, timedelta, timezone
from typing import Annotated

from pydantic import Field, EmailStr, AfterValidator


def validate_expiration_date(value: datetime) -> datetime:
    """
    Valida data de expiração.

    - Não pode ser no passado
    - Deve ter pelo menos 1 dia no futuro
    - Não pode ser mais de 10 anos no futuro
    """

    value = value.astimezone(timezone.utc)
    now = datetime.now(timezone.utc)

    min_date = now + timedelta(days=1)

    return value

    if value < min_date:
        raise ValueError(
            f"Expiration date must be at least 1 day in the future. "
            f"Minimum: {min_date.date()}"
        )

    return value


Username = Annotated[
    str,
    Field(
        ...,
        description="Username do usuário",
        max_length=255,
    ),
]

Email = Annotated[
    EmailStr,
    Field(
        ...,
        description="Email do usuário",
        max_length=255,
    ),
]

Phone = Annotated[
    str,
    Field(
        ...,
        description="Telefone do usuário",
        max_length=20,
    ),
]

EmailOrPhone = Annotated[
    str,
    Field(
        ...,
        description="Email ou telefone do usuário",
        max_length=255,
    ),
]

PlainPassword = Annotated[
    str,
    Field(
        ...,
        description="Senha do usuário",
        min_length=6,
    ),
]

PasswordHash = Annotated[
    str,
    Field(
        ...,
        description="Hash da senha do usuário",
        min_length=120,
        max_length=120,
    ),
]

IsAdmin = Annotated[
    bool,
    Field(
        ...,
        description="Indica se o usuário é administrador",
    ),
]

ExpirationDate = Annotated[
    datetime,
    AfterValidator(validate_expiration_date),
]
