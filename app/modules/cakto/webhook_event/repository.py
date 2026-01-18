from typing import Optional
from datetime import datetime
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import NoResultFound

from app.modules.cakto.webhook_event.model import WebhookEvent
from app.core.exceptions import NotFound


class WebhookEventRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_idempotency_key(self, key: str) -> WebhookEvent:

        try:
            result = await self.db.execute(
                select(WebhookEvent).where(WebhookEvent.idempotency_key == key)
            )
            return result.scalars().one()
        except NoResultFound as e:
            raise NotFound(
                "WebhookEvent with the given idempotency key not found"
            ) from e

    async def create(self, event: WebhookEvent) -> WebhookEvent:
        self.db.add(event)
        await self.db.flush()
        await self.db.refresh(event)
        return event

    async def mark_processed(
        self, webhook_id: int, processed_at: datetime
    ) -> WebhookEvent:
        result = await self.db.execute(
            select(WebhookEvent).where(WebhookEvent.id == webhook_id)
        )
        webhook = result.scalars().first()
        if webhook:
            webhook.processed = True
            webhook.processed_at = processed_at
            await self.db.flush()
            await self.db.refresh(webhook)
        return webhook

    async def increment_error_count(
        self, webhook_id: int, error_message: str
    ) -> WebhookEvent:
        result = await self.db.execute(
            select(WebhookEvent).where(WebhookEvent.id == webhook_id)
        )
        webhook = result.scalars().first()
        if webhook:
            webhook.error_count += 1
            webhook.last_error = error_message
            await self.db.flush()
            await self.db.refresh(webhook)
        return webhook
