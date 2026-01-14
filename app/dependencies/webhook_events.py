from typing import Annotated

from fastapi import Depends

from app.dependencies.db import DBSession
from app.repositories.webhook_events import WebhookEventRepository
from app.services.webhook_events import WebhookEventService


def get_webhook_event_repository(db: DBSession) -> WebhookEventRepository:
    return WebhookEventRepository(db)


def get_webhook_event_service(
    repo: WebhookEventRepository = Depends(get_webhook_event_repository),
) -> WebhookEventService:
    return WebhookEventService(repo)


WebhookEventServiceDep = Annotated[
    WebhookEventService, Depends(get_webhook_event_service)
]
