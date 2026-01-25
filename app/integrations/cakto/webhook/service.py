"""Service para processamento de webhooks da Cakto (por pacote webhook_event)."""

import hashlib
import logging
from datetime import datetime, timedelta

from app.integrations.cakto.refund.service import RefundService
from app.modules.cakto.order_status_history.service import OrderStatusHistoryService
from app.modules.cakto.order_status_history.model import OrderStatusHistory
from app.modules.cakto.webhook_event.model import WebhookEvent
from app.modules.cakto.webhook_event.repository import WebhookEventRepository
from app.modules.cakto.webhook_event.schemas import (
    CaktoCustomerData,
    CaktoProductData,
    CaktoWebhookPayload,
    WebhookResponse,
    CaktoWebhookData,
)
from app.core.config import settings
from app.core.exceptions import NotFound, ValidationError, ForbiddenAction

from app.modules.users.model import User
from app.modules.users.schemas import UserCreate
from app.modules.users.service import UserService
from app.modules.auth.service import AuthService
from app.modules.cakto.order_status_history.service import OrderStatusHistoryService

from app.integrations.cakto.pix_gerado.service import PixGeradoService
from app.integrations.cakto.purchase_approved.service import PurchaseApprovedService

logger = logging.getLogger(__name__)


class WebhookEventService:

    def __init__(
        self,
        repo: WebhookEventRepository,
        auth_service: AuthService,
        status_history_service: OrderStatusHistoryService,
        user_service: UserService,
        pix_gerado_service: PixGeradoService,
        purchase_approved_service: PurchaseApprovedService,
        refund_service: RefundService,
    ) -> None:

        self.repo = repo
        self.auth_service = auth_service
        self.status_history_service = status_history_service
        self.user_service = user_service
        self.pix_gerado_service = pix_gerado_service
        self.purchase_approved_service = purchase_approved_service
        self.refund_service = refund_service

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

        await self._register_user_if_not_exists(
            customer=payload.data.customer,
            product=payload.data.product,
        )

        # Registrar o webhook
        webhook = await self._create_webhook_event_from_payload(payload=payload)

        # Processar o webhook conforme o tipo de evento
        event_processing = {
            "pix_gerado": self._process_pix_gerado,
            "purchase_approved": self._process_purchase_approved,
            "refund": self._process_refund,
        }
        event_processing_func = event_processing[payload.event]

        try:
            await event_processing_func(payload.data)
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

    def _generate_idempotency_key(
        self,
        external_order_id: str,
        event_type: str,
        timestamp: datetime,
    ) -> str:
        data = f"{external_order_id}:{event_type}:{timestamp.isoformat()}"
        return hashlib.sha256(data.encode()).hexdigest()

    def _validate_secret(self, secret: str) -> bool:
        return secret == settings.CAKTO_WEBHOOK_SECRET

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

    async def _register_user(
        self,
        customer: CaktoCustomerData,
        product: CaktoProductData,
    ) -> User:
        """
        Converte CaktoCustomerData para UserCreate.

        Args:
            customer (CaktoCustomerData):
                Dados do cliente recebidos do webhook.
            product (CaktoProductData):
                Dados do produto associado ao pedido.
        """

        # Tratamento temporário para a definição da expiração
        expirations = {
            "Poupa Já - Assistente Financeiro - Mensal - Básico": (30, False),
            "Poupa Já - Assistente Financeiro Anual - Básico": (365, False),
            "Poupa Já - Assistente Financeiro - Mensal - Premium": (30, True),
            "Poupa Já -  Assistente Financeiro -  Anual - Premium": (365, True),
        }

        expiration = expirations.get(product.name)
        if expiration is None:
            raise NotFound(f"Produto não mapeado para expiração: {product.name}")

        return await self.auth_service.register(
            data=UserCreate(
                username=customer.name,
                phone=customer.phone,
                email=customer.email,
                doc_type=customer.docType,
                doc_number=customer.docNumber,
                password=customer.docNumber or customer.phone,
                expiration=datetime.now() + timedelta(days=expiration[0]),
                is_premium=expiration[1],
            )
        )

    async def _register_user_if_not_exists(
        self,
        customer: CaktoCustomerData,
        product: CaktoProductData,
    ) -> User:
        """
        Busca um usuário existente ou registra um novo.

        Args:
            customer (CaktoCustomerData):
                Dados do cliente recebido.
            product (CaktoProductData):
                Dados do produto associado ao pedido.
        """

        try:
            return await self.user_service.find(email=customer.email)
        except NotFound:
            return await self._register_user(customer=customer, product=product)

    async def _process_pix_gerado(
        self,
        data: CaktoWebhookData,
    ) -> None:

        await self.pix_gerado_service.process(data=data)

    async def _process_purchase_approved(
        self,
        data: CaktoWebhookData,
    ) -> None:

        await self.purchase_approved_service.process(data=data)

    async def _process_refund(
        self,
        data: CaktoWebhookData,
    ) -> None:

        await self.refund_service.process(data=data)
