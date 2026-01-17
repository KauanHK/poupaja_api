"""Router interno para webhooks da Cakto."""

from fastapi import APIRouter, status, HTTPException
import logging

from app.modules.cakto.schemas import CaktoWebhookPayload, WebhookResponse
from app.modules.cakto.deps import CaktoServiceDep
from app.core.exceptions import ValidationError

router = APIRouter()
logger = logging.getLogger(__name__)


@router.post("/cakto", response_model=WebhookResponse, status_code=status.HTTP_200_OK)
async def receive_cakto_webhook(
    payload: CaktoWebhookPayload,
    service: CaktoServiceDep,
):
    """
    Recebe e processa webhooks da Cakto.

    Eventos suportados:
    - pix_gerado: PIX gerado, aguardando pagamento
    - purchase_approved: Compra aprovada/paga
    - purchase_refunded: Compra reembolsada
    - purchase_canceled: Compra cancelada
    - purchase_chargedback: Chargeback

    Args:
        payload: Dados do webhook da Cakto
        service: Serviço de processamento

    Returns:
        WebhookResponse com status e informações
    """
    try:
        logger.info(
            f"Received Cakto webhook: event={payload.event}, order_id={payload.data.id}"
        )

        result = await service.process_webhook(payload)

        return WebhookResponse(
            success=result["success"],
            message=result["message"],
            order_id=result.get("order_id"),
            event_id=result.get("event_id"),
        )

    except ValidationError as e:
        logger.error(f"Validation error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    except Exception as e:
        logger.error(f"Error processing webhook: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal error processing webhook",
        )
