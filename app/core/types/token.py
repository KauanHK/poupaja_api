from pydantic import Field
from typing import Annotated

AccessToken = Annotated[
    str,
    Field(
        ...,
        description="Token de acesso JWT",
        pattern=r"^[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+$",
        min_length=20,
    ),
]

TokenType = Annotated[
    str,
    Field(
        ...,
        description="Tipo do token de autenticação",
    ),
]
