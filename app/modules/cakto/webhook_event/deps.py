"""Dependências para Cakto."""

from typing import Annotated

from fastapi import Depends

from app.db.deps import DBSession
from app.integrations.cakto.refund.service import RefundService
from app.integrations.cakto.webhook.service import WebhookEventService
from app.modules.cakto.webhook_event.repository import WebhookEventRepository
from app.modules.cakto.order_status_history.deps import OrderStatusHistoryServiceDep
from app.integrations.cakto.pix_gerado.deps import CaktoPixGeradoServiceDep
from app.integrations.cakto.purchase_approved.deps import (
    CaktoPurchaseApprovedServiceDep,
)

from app.modules.auth.deps import AuthServiceDep
from app.modules.users.deps import UserServiceDep


def get_webhook_events_repository(db: DBSession):
    """Factory para criar WebhookEventRepository."""
    return WebhookEventRepository(db=db)


WebhookEventRepositoryDep = Annotated[
    WebhookEventRepository,
    Depends(get_webhook_events_repository),
]


def get_cakto_webhook_service(
    repo: WebhookEventRepositoryDep,
    auth_service: AuthServiceDep,
    status_history_service: OrderStatusHistoryServiceDep,
    user_service: UserServiceDep,
    pix_gerado_service: CaktoPixGeradoServiceDep,
    purchase_approved_service: CaktoPurchaseApprovedServiceDep,
) -> WebhookEventService:
    """Factory para criar WebhookEventService (processamento de webhooks)."""
    return WebhookEventService(
        repo=repo,
        auth_service=auth_service,
        status_history_service=status_history_service,
        user_service=user_service,
        pix_gerado_service=pix_gerado_service,
        purchase_approved_service=purchase_approved_service,
        refund_service=RefundService(
            auth_service=auth_service,
            user_service=user_service,
            status_history_service=status_history_service,
        ),
    )


CaktoWebhookServiceDep = Annotated[
    WebhookEventService, Depends(get_cakto_webhook_service)
]
