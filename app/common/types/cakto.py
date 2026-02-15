from typing import Annotated, Literal

from pydantic import Field

CaktoOrderStatus = Annotated[
    Literal[
        "waiting_payment",
        "paid",
        "refunded",
        "chargedback",
        "canceled",
    ],
    Field(
        description="Status do pedido no Cakto",
    ),
]
