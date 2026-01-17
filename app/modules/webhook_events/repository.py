"""Repository para operações com WebhookEvent."""

from typing import Sequence
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, Select, func

from app.common.base_repository import BaseRepository
from app.modules.webhook_events.model import WebhookEvent
from app.modules.webhook_events.schemas import QueryWebhookEvents
from app.core.exceptions import NotFound


class WebhookEventRepository(BaseRepository[WebhookEvent]):
    def __init__(self, db: AsyncSession) -> None:
        super().__init__(db, WebhookEvent)

    async def get_by_external_id(self, external_id: str) -> WebhookEvent | None:
        stmt = select(WebhookEvent).where(WebhookEvent.external_event_id == external_id)
        result = await self.db.execute(stmt)
        return result.scalars().first()

    async def get_unprocessed(self, limit: int | None = None) -> Sequence[WebhookEvent]:
        stmt = (
            select(WebhookEvent)
            .where(WebhookEvent.processed == False)
            .order_by(WebhookEvent.received_at.asc())
        )
        if limit:
            stmt = stmt.limit(limit)
        result = await self.db.execute(stmt)
        return result.scalars().all()

    async def get_by_id(self, id: int) -> WebhookEvent:
        evt = await self.db.get(WebhookEvent, id)
        if evt is None:
            raise NotFound(f"WebhookEvent with id {id} not found")
        return evt

    async def count(self, filters: QueryWebhookEvents | None = None) -> int:
        stmt = select(func.count(WebhookEvent.id))
        if filters is not None:
            stmt = self.get_select(stmt, filters)
        result = await self.db.execute(stmt)
        return result.scalar() or 0

    def get_select(self, base_stmt: Select, filters: QueryWebhookEvents) -> Select:
        if filters.processed is not None:
            base_stmt = base_stmt.where(WebhookEvent.processed == filters.processed)
        if filters.provider is not None:
            base_stmt = base_stmt.where(WebhookEvent.provider == filters.provider)
        if filters.event_type is not None:
            base_stmt = base_stmt.where(WebhookEvent.event_type == filters.event_type)
        return base_stmt
