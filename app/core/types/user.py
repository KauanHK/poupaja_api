from pydantic import Field
from typing import Annotated


Username = Annotated[
    str,
    Field(
        ...,
        description="Username do usuário",
        max_length=255,
    ),
]

Email = Annotated[
    str,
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
