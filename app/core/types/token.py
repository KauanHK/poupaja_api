from pydantic import Field
from typing import Annotated

AccessToken = Annotated[
    str,
    Field(...,
        description="Token de acesso JWT",
        min_length=119,
        max_length=120,
    ),
]

TokenType = Annotated[
    str,
    Field(...,
        description="Tipo do token de autenticação",
    ),
]
