from pydantic import Field
from typing import Annotated

TransactionType = Annotated[
    str,
    Field(
        ...,
        description="Tipo da transação",
        pattern="^(income|expense)$",
    ),
]
