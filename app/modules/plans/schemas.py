"""
Schemas dos planos.
"""

from typing import Annotated

from pydantic import AfterValidator

from app.core.exceptions import ValidationError


def plan_validator(value: str) -> str:
    """
    Validador para o nome do plano.
    Remove espaços duplos e espaços em branco nas extremidades.
    """

    plans = {
        "Poupa Já - Assistente Financeiro - Mensal - Básico",
        "Poupa Já - Assistente Financeiro Anual - Básico",
        "Poupa Já - Assistente Financeiro - Mensal - Premium",
        "Poupa Já - Assistente Financeiro - Anual - Premium",
    }

    value = value.replace("  ", " ").strip()
    if value not in plans:
        raise ValidationError(f"Plano desconhecido: '{value}'.")
    return value


type Plan = Annotated[
    str,
    AfterValidator(plan_validator),
]
