"""
Dependências do planos.
"""

from typing import Annotated

from fastapi import Depends

from app.modules.plans.service import PlanService


def get_plan_service():
    """Factory para criar PlanService."""
    return PlanService()


PlanServiceDep = Annotated[PlanService, Depends(get_plan_service)]
