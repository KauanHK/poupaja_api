"""Router interno para webhooks da Cakto."""

from fastapi import APIRouter, status

from app.modules.cakto.webhook_event.schemas import CaktoWebhookPayload
from app.modules.cakto.webhook_event.deps import CaktoWebhookServiceDep

router = APIRouter()


@router.post("/webhook", status_code=status.HTTP_204_NO_CONTENT)
async def receive_cakto_webhook(
    payload: CaktoWebhookPayload, service: CaktoWebhookServiceDep
):
    await service.process(payload)
