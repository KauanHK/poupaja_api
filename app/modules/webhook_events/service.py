"""Service para WebhookEvent."""

from typing import Sequence
import asyncio

from app.modules.webhook_events.repository import WebhookEventRepository
from app.modules.webhook_events.model import WebhookEvent
from app.modules.webhook_events.schemas import (
    WebhookEventCreate,
    QueryWebhookEvents,
)


class WebhookEventService:
    def __init__(self, repo: WebhookEventRepository) -> None:
        self.repo = repo

    async def create(self, data: WebhookEventCreate) -> WebhookEvent:
        # cria a partir do schema, aproveitando create_from_schema do repo
        return await self.repo.create_from_schema(data)

    async def get_by_external_id(self, external_id: str) -> WebhookEvent | None:
        return await self.repo.get_by_external_id(external_id)

    async def get_unprocessed(self, limit: int | None = None) -> Sequence[WebhookEvent]:
        return await self.repo.get_unprocessed(limit=limit)

    async def mark_processed(self, event: WebhookEvent) -> WebhookEvent:
        event.processed = True
        return await self.repo.update(event)

    async def get_by_id(self, id: int) -> WebhookEvent:
        return await self.repo.get_by_id(id)

    async def get_paginated(
        self,
        filters: QueryWebhookEvents | None = None,
        page: int = 1,
        page_size: int = 20,
    ) -> dict:
        if page < 1:
            page = 1
        if page_size < 1 or page_size > 100:
            page_size = 20

        offset = (page - 1) * page_size

        total, items = await asyncio.gather(
            self.repo.count(filters),
            self.repo.get_all(filters=filters, page=page, page_size=page_size),
        )

        total_pages = (total + page_size - 1) // page_size if total > 0 else 0

        return {
            "items": list(items),
            "total": total,
            "page": page,
            "page_size": page_size,
            "total_pages": total_pages,
        }
