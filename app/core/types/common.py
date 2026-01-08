from pydantic import Field, PositiveInt, AfterValidator, PlainSerializer
from typing import Annotated

from datetime import datetime, timezone
from decimal import Decimal

Id = Annotated[
    PositiveInt,
    Field(description="Identificador único positivo"),
]


def force_utc(v: datetime) -> datetime:
    if v.tzinfo is None:
        return v.replace(tzinfo=timezone.utc)
    return v.astimezone(timezone.utc)


DatetimeUTC = Annotated[
    datetime,
    AfterValidator(force_utc),
    # PlainSerializer(lambda x: x.isoformat().replace("+00:00", "Z"), return_type=str),
    Field(description="Data em formato ISO 8601 (UTC)"),
]

CreatedAt = DatetimeUTC

UpdatedAt = Annotated[
    DatetimeUTC,
    Field(description="Data de atualização em formato ISO 8601 (UTC)"),
]

Description = Annotated[
    str,
    Field(
        ...,
        description="Descrição",
        max_length=255,
    ),
]

ColorHex = Annotated[
    str,
    Field(
        description="Cor em formato hexadecimal (ex: #FF5733 ou #FF5733FF com alpha)",
        examples=["#FF5733", "#00FF00", "#0000FFFF"],
        min_length=7,
        max_length=9,
        pattern=r"^#[0-9A-Fa-f]{6}([0-9A-Fa-f]{2})?$",
    ),
]

MoneyAmount = Annotated[
    Decimal,
    Field(
        ...,
        description="Valor monetário",
        gt=0,
        max_digits=12,
        decimal_places=2,
    ),
]

PageSize = Annotated[
    PositiveInt,
    Field(description="Número de itens por página"),
]

Page = Annotated[
    PositiveInt,
    Field(description="Número da página"),
]
