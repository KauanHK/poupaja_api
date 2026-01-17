"""Service para processamento de webhooks da Cakto."""

import hashlib
import logging
from datetime import datetime, timedelta
from decimal import Decimal
from typing import Optional

from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.cakto.repository import CaktoRepository
from app.modules.cakto.schemas import CaktoWebhookPayload
from app.modules.cakto.customer.model import Customer
from app.modules.cakto.order.model import Order
from app.modules.cakto.payment.model import Payment
from app.modules.cakto.order_commission.model import OrderCommission
from app.modules.cakto.order_status_history.model import OrderStatusHistory
from app.modules.cakto.webhook_event.model import WebhookEvent
from app.modules.cakto.types import OrderStatus, PaymentStatus
from app.modules.users.model import User
from app.modules.users.repository import UserRepository
from app.core.config import settings
from app.core.exceptions import NotFound, ValidationError

logger = logging.getLogger(__name__)


class CaktoWebhookService:
    """Service para processar webhooks da Cakto."""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.repo = CaktoRepository(db)
        self.user_repo = UserRepository(db)

    def _generate_idempotency_key(
        self, external_order_id: str, event_type: str, timestamp: str
    ) -> str:
        """Gera chave de idempotência para o webhook."""
        data = f"{external_order_id}:{event_type}:{timestamp}"
        return hashlib.sha256(data.encode()).hexdigest()

    def _validate_secret(self, secret: str) -> bool:
        """Valida o secret do webhook."""
        return secret == settings.CAKTO_WEBHOOK_SECRET

    def _parse_decimal(self, value: str | Decimal) -> Decimal:
        """Parse de valor para Decimal."""
        if isinstance(value, Decimal):
            return value
        return Decimal(str(value))

    def _calculate_premium_expiration(self, offer_name: str) -> datetime:
        """Calcula data de expiração do premium baseado na oferta."""
        offer_lower = offer_name.lower()

        if "anual" in offer_lower or "ano" in offer_lower:
            return datetime.now() + timedelta(days=365)
        elif "mensal" in offer_lower or "mês" in offer_lower:
            return datetime.now() + timedelta(days=30)
        elif "semestral" in offer_lower:
            return datetime.now() + timedelta(days=180)
        elif "trimestral" in offer_lower:
            return datetime.now() + timedelta(days=90)
        else:
            # Default: 1 ano
            return datetime.now() + timedelta(days=365)

    async def process_webhook(self, payload: CaktoWebhookPayload) -> dict:
        """Processa webhook da Cakto."""

        # 1. Validar secret
        if not self._validate_secret(payload.secret):
            raise ValidationError("Invalid webhook secret")

        # 2. Gerar idempotency key
        timestamp = payload.data.createdAt
        idempotency_key = self._generate_idempotency_key(
            payload.data.id, payload.event, timestamp
        )

        # 3. Verificar se já foi processado
        existing_webhook = await self.repo.get_webhook_by_idempotency_key(
            idempotency_key
        )
        if existing_webhook and existing_webhook.processed:
            logger.info(f"Webhook already processed: {idempotency_key}")
            return {
                "success": True,
                "message": "Webhook already processed",
                "event_id": existing_webhook.id,
            }

        # 4. Criar registro do webhook
        webhook = WebhookEvent(
            provider="cakto",
            event_type=payload.event,
            external_order_id=payload.data.id,
            idempotency_key=idempotency_key,
            payload=payload.model_dump(mode='json'),
            processed=False,
            error_count=0,
        )
        webhook = await self.repo.create_webhook_event(webhook)

        try:
            # 5. Processar evento
            if payload.event == "pix_gerado":
                result = await self._process_pix_gerado(payload, webhook.id)
            elif payload.event == "purchase_approved":
                result = await self._process_purchase_approved(payload, webhook.id)
            elif payload.event == "purchase_refunded":
                result = await self._process_refunded(payload, webhook.id)
            elif payload.event == "purchase_canceled":
                result = await self._process_purchase_canceled(payload, webhook.id)
            elif payload.event == "purchase_chargedback":
                result = await self._process_purchase_chargedback(payload, webhook.id)
            else:
                raise ValidationError(f"Unknown event type: {payload.event}")

            # 6. Commit da transação
            await self.db.commit()

            # 7. Marcar webhook como processado
            await self.repo.mark_webhook_processed(webhook.id, datetime.now())
            await self.db.commit()

            return result

        except Exception as e:
            await self.db.rollback()
            logger.error(f"Error processing webhook: {str(e)}", exc_info=True)

            # Incrementar contador de erros
            await self.repo.increment_webhook_error_count(webhook.id, str(e))
            await self.db.commit()

            raise

    async def _process_pix_gerado(
        self, payload: CaktoWebhookPayload, webhook_id: int
    ) -> dict:
        """Processa evento pix_gerado."""
        data = payload.data

        # 1. Buscar ou criar Customer
        customer = await self.repo.get_customer_by_email(data.customer.email)
        if not customer:
            customer = Customer(
                email=data.customer.email,
                name=data.customer.name,
                phone=data.customer.phone,
                doc_type=data.customer.docType,
                doc_number=data.customer.docNumber,
                birth_date=(
                    None
                    if not data.customer.birthDate
                    else datetime.fromisoformat(data.customer.birthDate)
                ),
            )
            customer = await self.repo.create_customer(customer)

        # 2. Buscar ou criar User
        try:
            user = await self.user_repo.find(email=data.customer.email)
        except NotFound:

            user = User(
                name=data.customer.name,
                email=data.customer.email,
                phone=data.customer.phone,
                password_hash=data.customer.phone,
                is_active=False,
                is_premium=False,
            )
            self.db.add(user)
            await self.db.flush()
            await self.db.refresh(user)

        # Associar customer ao user
        if not customer.user_id:
            customer.user_id = user.id
            await self.repo.update_order(customer)

        # 3. Verificar se order já existe
        existing_order = await self.repo.get_order_by_external_id(data.id)
        if existing_order:
            logger.info(f"Order already exists: {data.id}")
            return {
                "success": True,
                "message": "Order already exists",
                "order_id": existing_order.id,
                "event_id": webhook_id,
            }

        # 4. Criar Order
        order = Order(
            user_id=user.id,
            customer_id=customer.id,
            external_order_id=data.id,
            ref_id=data.refId,
            checkout_id=data.checkout,
            offer_id=data.offer.id,
            offer_name=data.offer.name,
            product_id=data.product.id,
            product_name=data.product.name,
            base_amount=data.baseAmount,
            discount_amount=self._parse_decimal(data.discount),
            final_amount=data.amount,
            coupon_code=data.couponCode,
            subscription_id=data.subscription,
            status=OrderStatus.PENDING,
            utm_source=data.utm_source,
            utm_medium=data.utm_medium,
            utm_campaign=data.utm_campaign,
            utm_term=data.utm_term,
            utm_content=data.utm_content,
        )
        order = await self.repo.create_order(order)

        # 5. Criar Payment
        pix_qr = data.pix.qrCode if data.pix else None
        pix_expires = (
            datetime.fromisoformat(data.pix.expirationDate) if data.pix else None
        )

        payment = Payment(
            user_id=user.id,
            order_id=order.id,
            payment_method=data.paymentMethod,
            payment_method_name=data.paymentMethodName,
            installments=data.installments,
            base_amount=data.baseAmount,
            discount_amount=self._parse_decimal(data.discount),
            amount=data.amount,
            fees=data.fees,
            status=PaymentStatus.PENDING,
            pix_qr_code=pix_qr,
            pix_expires_at=pix_expires,
        )
        payment = await self.repo.create_payment(payment)

        # 6. Registrar histórico de status
        history = OrderStatusHistory(
            order_id=order.id,
            old_status=None,
            new_status=OrderStatus.PENDING,
            reason="PIX gerado via webhook",
            changed_by="webhook",
        )
        await self.repo.create_status_history(history)

        logger.info(f"PIX gerado processado: order_id={order.id}")

        return {
            "success": True,
            "message": "PIX gerado processed successfully",
            "order_id": order.id,
            "event_id": webhook_id,
        }

    async def _process_purchase_approved(
        self, payload: CaktoWebhookPayload, webhook_id: int
    ) -> dict:
        """Processa evento purchase_approved."""
        data = payload.data

        # 1. Buscar Order
        order = await self.repo.get_order_by_external_id(data.id)

        if not order:
            # Se order não existir, criar (caso approved chegue antes de pix_gerado)
            logger.warning(
                f"Order not found for approved event: {data.id}, creating..."
            )
            return await self._process_pix_gerado(payload, webhook_id)

        # 2. Atualizar Order
        order.status = OrderStatus.PAID
        order.paid_at = (
            datetime.fromisoformat(data.paidAt) if data.paidAt else datetime.now()
        )
        await self.repo.update_order(order)

        # 3. Atualizar Payment
        payment = await self.repo.get_payment_by_order_id(order.id)
        if payment:
            payment.status = PaymentStatus.PAID
            payment.paid_at = order.paid_at
            await self.repo.update_payment(payment)

        # 4. Criar Commissions
        for comm_data in data.commissions:
            commission = OrderCommission(
                order_id=order.id,
                user_email=comm_data.user,
                amount=comm_data.totalAmount,
                percentage=comm_data.percentage,
                commission_type=comm_data.type,
            )
            await self.repo.create_commission(commission)

        # 5. Atualizar User para Premium
        if order.user_id:
            user = await self.user_repo.get_by_id(order.user_id)
            if user:
                user.is_premium = True
                user.is_active = True
                user.expiration = self._calculate_premium_expiration(order.offer_name)
                await self.db.flush()

        # 6. Registrar histórico
        history = OrderStatusHistory(
            order_id=order.id,
            old_status=OrderStatus.PENDING,
            new_status=OrderStatus.PAID,
            reason="Pagamento aprovado via webhook",
            changed_by="webhook",
        )
        await self.repo.create_status_history(history)

        logger.info(f"Purchase approved processado: order_id={order.id}")

        return {
            "success": True,
            "message": "Purchase approved processed successfully",
            "order_id": order.id,
            "event_id": webhook_id,
        }

    async def _process_refunded(
        self, payload: CaktoWebhookPayload, webhook_id: int
    ) -> dict:
        """Processa evento purchase_refunded."""
        data = payload.data

        order = await self.repo.get_order_by_external_id(data.id)
        if not order:
            raise ValidationError(f"Order not found: {data.id}")

        old_status = order.status
        order.status = OrderStatus.REFUNDED
        order.refunded_at = (
            datetime.fromisoformat(data.refundedAt)
            if data.refundedAt
            else datetime.now()
        )
        await self.repo.update_order(order)

        # Atualizar payment
        payment = await self.repo.get_payment_by_order_id(order.id)
        if payment:
            payment.status = PaymentStatus.REFUNDED
            payment.refunded_at = order.refunded_at
            await self.repo.update_payment(payment)

        # Remover premium do usuário
        if order.user_id:
            user = await self.user_repo.get_by_id(order.user_id)
            if user:
                user.is_premium = False
                await self.db.flush()

        # Histórico
        history = OrderStatusHistory(
            order_id=order.id,
            old_status=old_status,
            new_status=OrderStatus.REFUNDED,
            reason=data.refund_reason or "Reembolso via webhook",
            changed_by="webhook",
        )
        await self.repo.create_status_history(history)

        return {
            "success": True,
            "message": "Purchase refunded processed successfully",
            "order_id": order.id,
            "event_id": webhook_id,
        }
