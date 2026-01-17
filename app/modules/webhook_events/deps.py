from typing import Annotated

from fastapi import Depends

from app.db.deps import DBSession
from app.modules.webhook_events.repository import WebhookEventRepository
from app.modules.webhook_events.service import WebhookEventService


def get_webhook_event_repository(db: DBSession) -> WebhookEventRepository:
    return WebhookEventRepository(db)


def get_webhook_event_service(
    repo: WebhookEventRepository = Depends(get_webhook_event_repository),
) -> WebhookEventService:
    return WebhookEventService(repo)


WebhookEventServiceDep = Annotated[
    WebhookEventService, Depends(get_webhook_event_service)
]
