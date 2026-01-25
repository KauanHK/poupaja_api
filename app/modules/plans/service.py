"""
Serviço de planos.
"""

from datetime import datetime, timedelta, timezone

# TODO: Implementar serviço de planos


class PlanService:

    def __init__(self) -> None:
        self._plans = {
            "Poupa Já - Assistente Financeiro - Mensal - Básico": (30, False),
            "Poupa Já - Assistente Financeiro Anual - Básico": (365, False),
            "Poupa Já - Assistente Financeiro - Mensal - Premium": (30, True),
            "Poupa Já -  Assistente Financeiro -  Anual - Premium": (365, True),
        }
    
    def calculate_expiration(self, plan_name: str) -> datetime:
        """
        Retorna os dias de expiração do plano.

        Args:
            plan_name (str): Nome do plano.

        Returns:
            int: Dias de expiração do plano.

        Raises:
            KeyError: Se o plano não existir.
        """

        plan_name = plan_name.replace("  ", " ").strip()
        plan = self._plans.get(plan_name)
        if plan is None:
            raise KeyError(f"Plano '{plan_name}' não encontrado.")
        
        return datetime.now(timezone.utc) + timedelta(days=plan[0])
    
    def is_premium(self, plan_name: str) -> bool:
        """
        Calcula a data de expiração com base nos dias do plano.

        Args:
            plan_name (str): Nome do plano.

        Returns:
            bool: Indica se o plano é premium.
        """

        plan_name = plan_name.replace("  ", " ").strip()
        plan = self._plans.get(plan_name)
        if plan is None:
            raise KeyError(f"Plano '{plan_name}' não encontrado.")
        
        return plan[1]
