from typing import Annotated
from datetime import datetime, timezone
from pydantic import Field, PositiveInt, AfterValidator, PlainSerializer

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
    PlainSerializer(lambda x: x.isoformat().replace("+00:00", "Z"), return_type=str),
    Field(description="Data em formato ISO 8601 (UTC)")
]

CreatedAt = Annotated[
    DatetimeUTC,
    Field(default_factory=lambda: datetime.now(timezone.utc))
]

UpdatedAt = Annotated[
    DatetimeUTC,
    Field(default=None)
]
