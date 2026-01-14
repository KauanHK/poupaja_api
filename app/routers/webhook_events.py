from fastapi import APIRouter, Depends, status

from app.schemas.webhook_events import (
    WebhookEventCreate,
    WebhookEventRead,
    QueryWebhookEvents,
    PaginatedWebhookEvents,
)
from app.dependencies.webhook_events import (
    WebhookEventServiceDep,
)
from app.dependencies.auth import BotOrAdminUserDep

router = APIRouter()


@router.post("/", response_model=WebhookEventRead, status_code=status.HTTP_201_CREATED)
async def create_webhook_event(
    payload: WebhookEventCreate,
    service: WebhookEventServiceDep,
    _admin: BotOrAdminUserDep,
):
    return await service.create(payload)


@router.get("/", response_model=PaginatedWebhookEvents)
async def list_webhook_events(
    service: WebhookEventServiceDep,
    _admin: BotOrAdminUserDep,
    query: QueryWebhookEvents = Depends(),
):
    return await service.get_paginated(
        filters=query, page=query.page, page_size=query.page_size
    )


@router.get("/{evt_id}", response_model=WebhookEventRead)
async def get_webhook_event(
    evt_id: int, service: WebhookEventServiceDep, _admin: BotOrAdminUserDep
):
    return await service.get_by_id(evt_id)


@router.post("/{evt_id}/mark-processed", response_model=WebhookEventRead)
async def mark_processed(
    evt_id: int, service: WebhookEventServiceDep, _admin: BotOrAdminUserDep
):
    ev = await service.get_by_id(evt_id)
    return await service.mark_processed(ev)
