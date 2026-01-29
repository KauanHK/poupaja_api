"""Dependências para Cakto - Purchase Approved."""

from typing import Annotated

from fastapi import Depends

from app.integrations.cakto.purchase_approved.service import PurchaseApprovedService
from app.modules.auth.deps import AuthServiceDep
from app.modules.users.deps import UserServiceDep


def get_cakto_purchase_approved_service(
    auth_service: AuthServiceDep,
    user_service: UserServiceDep,
) -> PurchaseApprovedService:
    """Factory para criar PurchaseApprovedService (processamento de webhooks)."""

    return PurchaseApprovedService(
        auth_service=auth_service,
        user_service=user_service,
    )


CaktoPurchaseApprovedServiceDep = Annotated[
    PurchaseApprovedService, Depends(get_cakto_purchase_approved_service)
]
