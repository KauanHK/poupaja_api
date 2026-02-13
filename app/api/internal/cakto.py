"""Router interno para webhooks da Cakto."""

from fastapi import APIRouter, status, Query

from app.modules.cakto.webhook_event.schemas import CaktoWebhookPayload, WebhookResponse
from app.modules.cakto.webhook_event.deps import CaktoWebhookServiceDep
from app.integrations.cakto.api.orders.deps import CaktoOrdersClientDep

router = APIRouter()


@router.post("/webhook", response_model=WebhookResponse, status_code=status.HTTP_200_OK)
async def receive_cakto_webhook(
    payload: CaktoWebhookPayload,
    service: CaktoWebhookServiceDep,
):
    return await service.process(payload)


@router.get("/orders", status_code=status.HTTP_200_OK, response_model=dict)
async def list_cakto_orders(
    client: CaktoOrdersClientDep,
    page: int = Query(1, ge=1)
):
    return await client.list_orders(
        page=page,
    )
