"""Service para processamento de webhooks da Cakto (por pacote webhook_event)."""

import hashlib
import logging
from datetime import datetime, timedelta
from decimal import Decimal

from app.modules.cakto.order_status_history.service import OrderStatusHistoryService
from app.modules.cakto.order_status_history.model import OrderStatusHistory
from app.modules.cakto.webhook_event.model import WebhookEvent
from app.modules.cakto.webhook_event.repository import WebhookEventRepository
from app.modules.cakto.webhook_event.schemas import CaktoWebhookPayload, WebhookResponse
from app.core.config import settings
from app.core.exceptions import NotFound, ValidationError, ForbiddenAction

from app.modules.users.service import UserService
from app.modules.auth.service import AuthService
from app.modules.cakto.order_status_history.service import OrderStatusHistoryService

from app.integrations.cakto.pix_gerado.service import PixGeradoService

logger = logging.getLogger(__name__)


class WebhookEventService:

    def __init__(
        self,
        repo: WebhookEventRepository,
        auth_service: AuthService,
        status_history_service: OrderStatusHistoryService,
        user_service: UserService,
        pix_gerado_service: PixGeradoService,
    ) -> None:

        self.repo = repo
        self.auth_service = auth_service
        self.status_history_service = status_history_service
        self.user_service = user_service
        self.pix_gerado_service = pix_gerado_service

    def _generate_idempotency_key(
        self,
        external_order_id: str,
        event_type: str,
        timestamp: str,
    ) -> str:
        data = f"{external_order_id}:{event_type}:{timestamp}"
        return hashlib.sha256(data.encode()).hexdigest()

    def _validate_secret(self, secret: str) -> bool:
        return secret == settings.CAKTO_WEBHOOK_SECRET

    def _parse_decimal(self, value: str | Decimal) -> Decimal:
        if isinstance(value, Decimal):
            return value
        return Decimal(str(value))

    def _calculate_premium_expiration(self, offer_name: str) -> datetime:
        offer_lower = offer_name.lower()
        if "anual" in offer_lower or "ano" in offer_lower:
            return datetime.now() + timedelta(days=365)
        elif "mensal" in offer_lower or "mês" in offer_lower:
            return datetime.now() + timedelta(days=30)
        elif "semestral" in offer_lower:
            return datetime.now() + timedelta(days=180)
        elif "trimestral" in offer_lower:
            return datetime.now() + timedelta(days=90)
        return datetime.now() + timedelta(days=365)

    async def _get_existing_webhook(
        self, payload: CaktoWebhookPayload
    ) -> WebhookEvent | None:

        timestamp = payload.data.createdAt
        idempotency_key = self._generate_idempotency_key(
            external_order_id=payload.data.id,
            event_type=payload.event,
            timestamp=timestamp,
        )

        try:
            return await self.repo.get_by_idempotency_key(key=idempotency_key)
        except NotFound:
            return None

    async def _create_webhook_event_from_payload(
        self,
        payload: CaktoWebhookPayload,
    ) -> WebhookEvent:

        timestamp = payload.data.createdAt
        idempotency_key = self._generate_idempotency_key(
            external_order_id=payload.data.id,
            event_type=payload.event,
            timestamp=timestamp,
        )

        webhook = WebhookEvent(
            provider="cakto",
            event_type=payload.event,
            external_order_id=payload.data.id,
            idempotency_key=idempotency_key,
            processed=False,
            error_count=0,
        )
        webhook = await self.repo.create(webhook)
        return webhook

    async def process(self, payload: CaktoWebhookPayload) -> WebhookResponse:

        # Validar secret do webhook
        if not self._validate_secret(payload.secret):
            raise ForbiddenAction("Invalid webhook secret")

        # Verificar se o webhook já foi processado
        existing_webhook = await self._get_existing_webhook(payload)
        if existing_webhook is not None and existing_webhook.processed:
            logger.info(
                "Webhook already processed: %s", existing_webhook.idempotency_key
            )
            return WebhookResponse(
                success=True,
                message="Webhook already processed",
                event_id=existing_webhook.id,
                order_id=existing_webhook.external_order_id,
            )

        # Processar o webhook conforme o tipo de evento
        event_processing = {
            "pix_gerado": self._process_pix_gerado,
            "purchase_approved": self._process_purchase_approved,
            "purchase_refunded": self._process_purchase_refunded,
        }
        event_processing_func = event_processing.get(payload.event)

        # Validar se o evento é suportado
        # TODO: Futuramente, adicionar tratamento para eventos desconhecidos
        if event_processing_func is None:
            raise ValidationError(f"Unknown event type: {payload.event}")

        # Registrar o webhook
        webhook = await self._create_webhook_event_from_payload(payload=payload)

        try:
            await event_processing_func(payload, webhook.id)
        except Exception as e:
            logger.error(f"Error processing webhook: {str(e)}", exc_info=True)
            await self.repo.increment_error_count(webhook.id, str(e))
            raise

        await self.repo.mark_processed(webhook.id, datetime.now())
        await self.repo.db.commit()

        return WebhookResponse(
            success=True,
            message="Webhook processed successfully",
            event_id=webhook.id,
            order_id=webhook.external_order_id,
        )

    async def _process_pix_gerado(
        self, payload: CaktoWebhookPayload, webhook_id: int
    ) -> None:

        await self.pix_gerado_service.process(payload=payload)

    async def _process_purchase_approved(
        self, payload: CaktoWebhookPayload, webhook_id: int
    ) -> WebhookResponse:
        data = payload.data
        order = await self.order_repo.get_by_external_id(data.id)
        if not order:
            logger.warning(
                f"Order not found for approved event: {data.id}, creating..."
            )
            return await self._process_pix_gerado(payload, webhook_id)

        order.status = OrderStatus.PAID
        order.paid_at = (
            datetime.fromisoformat(data.paidAt) if data.paidAt else datetime.now()
        )
        await self.order_repo.update(order)

        payment = await self.payment_repo.get_by_order_id(order.id)
        if payment:
            payment.status = PaymentStatus.PAID
            payment.paid_at = order.paid_at
            await self.payment_repo.update(payment)

        for comm_data in data.commissions:
            commission = OrderCommission(
                order_id=order.id,
                user_email=comm_data.user,
                amount=comm_data.totalAmount,
                percentage=comm_data.percentage,
                commission_type=comm_data.type,
            )
            await self.commission_repo.create(commission)

        if order.user_id:
            user = await self.user_service.get_by_id(order.user_id)
            if user:
                user.is_premium = True
                user.is_active = True
                user.expiration = self._calculate_premium_expiration(order.offer_name)
                await self.db.flush()

        history = OrderStatusHistory(
            order_id=order.id,
            old_status=OrderStatus.PENDING,
            new_status=OrderStatus.PAID,
        )
        await self.status_repo.create(history)

        return {
            "success": True,
            "message": "Purchase approved processed successfully",
            "order_id": order.id,
            "event_id": webhook_id,
        }

    async def _process_purchase_refunded(
        self, payload: CaktoWebhookPayload, webhook_id: int
    ) -> dict:
        data = payload.data
        order = await self.order_repo.get_by_external_id(data.id)
        if not order:
            raise ValidationError(f"Order not found: {data.id}")

        old_status = order.status
        order.status = OrderStatus.REFUNDED
        order.refunded_at = (
            datetime.fromisoformat(data.refundedAt)
            if data.refundedAt
            else datetime.now()
        )
        await self.order_repo.update(order)

        payment = await self.payment_repo.get_by_order_id(order.id)
        if payment:
            payment.status = PaymentStatus.REFUNDED
            payment.refunded_at = order.refunded_at
            await self.payment_repo.update(payment)

        if order.user_id:
            user = await self.user_service.get_by_id(order.user_id)
            if user:
                user.is_premium = False
                await self.db.flush()

        history = OrderStatusHistory(
            order_id=order.id,
            old_status=old_status,
            new_status=OrderStatus.REFUNDED,
        )
        await self.status_repo.create(history)

        return {
            "success": True,
            "message": "Purchase refunded processed successfully",
            "order_id": order.id,
            "event_id": webhook_id,
        }
