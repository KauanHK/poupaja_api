from pydantic import Field
from typing import Annotated


NameContainsStr = Annotated[
    str,
    Field(
        description='Busca parcial no nome'
    ),
]
