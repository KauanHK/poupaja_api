"""
Pydantic response types.
"""

from typing import Annotated

from pydantic import Field

type Items[T] = Annotated[
    list[T],
    Field(
        description="Lista de itens da página atual"
    ),
]

type TotalItems = Annotated[
    int,
    Field(
        description="Total de registros no banco",
        ge=0,
    ),
]

type Page = Annotated[
    int,
    Field(
        description="Número da página",
        ge=1,
    ),
]

type PageSize = Annotated[
    int,
    Field(
        description="Número de itens por página",
        ge=1,
        le=100
    ),
]

type TotalPages = Annotated[
    int,
    Field(
        description="Total de páginas disponíveis",
        ge=0,
    )
]
