"""Repository para operações com Cakto (Orders, Customers, Payments, Webhooks)."""

from typing import Optional
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_

from app.modules.cakto.customer.model import Customer
from app.modules.cakto.order.model import Order
from app.modules.cakto.payment.model import Payment
from app.modules.cakto.order_commission.model import OrderCommission
from app.modules.cakto.order_status_history.model import OrderStatusHistory
from app.modules.cakto.webhook_event.model import WebhookEvent
from app.core.exceptions import NotFound


class CaktoRepository:
    """Repository para operações com Cakto."""

    def __init__(self, db: AsyncSession):
        self.db = db

    # ========== Customer ==========

    async def get_customer_by_email(self, email: str) -> Optional[Customer]:
        """Busca cliente por email."""
        stmt = select(Customer).where(Customer.email == email)
        result = await self.db.execute(stmt)
        return result.scalars().first()

    async def get_customer_by_doc(self, doc_number: str) -> Optional[Customer]:
        """Busca cliente por documento."""
        stmt = select(Customer).where(Customer.doc_number == doc_number)
        result = await self.db.execute(stmt)
        return result.scalars().first()

    async def create_customer(self, customer: Customer) -> Customer:
        """Cria um novo cliente."""
        self.db.add(customer)
        await self.db.flush()
        await self.db.refresh(customer)
        return customer

    # ========== Order ==========

    async def get_order_by_external_id(self, external_order_id: str) -> Optional[Order]:
        """Busca pedido por ID externo da Cakto."""
        stmt = select(Order).where(Order.external_order_id == external_order_id)
        result = await self.db.execute(stmt)
        return result.scalars().first()

    async def create_order(self, order: Order) -> Order:
        """Cria um novo pedido."""
        self.db.add(order)
        await self.db.flush()
        await self.db.refresh(order)
        return order

    async def update_order(self, order: Order) -> Order:
        """Atualiza um pedido."""
        await self.db.flush()
        await self.db.refresh(order)
        return order

    # ========== Payment ==========

    async def get_payment_by_order_id(self, order_id: int) -> Optional[Payment]:
        """Busca pagamento por ID do pedido."""
        stmt = select(Payment).where(Payment.order_id == order_id)
        result = await self.db.execute(stmt)
        return result.scalars().first()

    async def create_payment(self, payment: Payment) -> Payment:
        """Cria um novo pagamento."""
        self.db.add(payment)
        await self.db.flush()
        await self.db.refresh(payment)
        return payment

    async def update_payment(self, payment: Payment) -> Payment:
        """Atualiza um pagamento."""
        await self.db.flush()
        await self.db.refresh(payment)
        return payment

    # ========== Order Commission ==========

    async def create_commission(self, commission: OrderCommission) -> OrderCommission:
        """Cria uma comissão."""
        self.db.add(commission)
        await self.db.flush()
        await self.db.refresh(commission)
        return commission

    # ========== Order Status History ==========

    async def create_status_history(
        self, history: OrderStatusHistory
    ) -> OrderStatusHistory:
        """Registra mudança de status."""
        self.db.add(history)
        await self.db.flush()
        await self.db.refresh(history)
        return history

    # ========== Webhook Event ==========

    async def get_webhook_by_idempotency_key(self, key: str) -> Optional[WebhookEvent]:
        """Busca webhook por chave de idempotência."""
        stmt = select(WebhookEvent).where(WebhookEvent.idempotency_key == key)
        result = await self.db.execute(stmt)
        return result.scalars().first()

    async def create_webhook_event(self, event: WebhookEvent) -> WebhookEvent:
        """Cria um evento de webhook."""
        self.db.add(event)
        await self.db.flush()
        await self.db.refresh(event)
        return event

    async def update_webhook_event(self, event: WebhookEvent) -> WebhookEvent:
        """Atualiza um evento de webhook."""
        await self.db.flush()
        await self.db.refresh(event)
        return event

    async def mark_webhook_processed(
        self, webhook_id: int, processed_at: datetime
    ) -> WebhookEvent:
        """Marca webhook como processado."""
        stmt = select(WebhookEvent).where(WebhookEvent.id == webhook_id)
        result = await self.db.execute(stmt)
        webhook = result.scalars().first()

        if not webhook:
            raise NotFound(f"Webhook event {webhook_id} not found")

        webhook.processed = True
        webhook.processed_at = processed_at

        await self.db.flush()
        await self.db.refresh(webhook)
        return webhook

    async def increment_webhook_error_count(
        self, webhook_id: int, error_message: str
    ) -> WebhookEvent:
        """Incrementa contador de erros do webhook."""
        stmt = select(WebhookEvent).where(WebhookEvent.id == webhook_id)
        result = await self.db.execute(stmt)
        webhook = result.scalars().first()

        if not webhook:
            raise NotFound(f"Webhook event {webhook_id} not found")

        webhook.error_count += 1
        webhook.last_error = error_message

        await self.db.flush()
        await self.db.refresh(webhook)
        return webhook
