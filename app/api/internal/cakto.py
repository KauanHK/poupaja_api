"""Router interno para webhooks da Cakto."""

from fastapi import APIRouter, status

from app.modules.cakto.webhook_event.schemas import CaktoWebhookPayload, WebhookResponse
from app.modules.cakto.webhook_event.deps import CaktoWebhookServiceDep

router = APIRouter()


@router.post("/webhook", response_model=WebhookResponse, status_code=status.HTTP_200_OK)
async def receive_cakto_webhook(
    payload: CaktoWebhookPayload,
    service: CaktoWebhookServiceDep,
):
    return await service.process(payload)
