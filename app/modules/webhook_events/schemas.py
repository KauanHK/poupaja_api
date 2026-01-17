from enum import Enum
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class Provider(str, Enum):
    CAKTO = "cakto"


class WebhookEventCreate(BaseModel):
    provider: Provider | None = Provider.CAKTO
    event_type: str
    external_event_id: str
    payload: dict


class WebhookEventRead(BaseModel):
    id: int
    provider: Provider
    event_type: str
    external_event_id: str
    payload: dict
    processed: bool
    received_at: datetime

    model_config = ConfigDict(from_attributes=True)


class QueryWebhookEvents(BaseModel):
    page: int = 1
    page_size: int = 20
    processed: bool | None = None
    provider: Provider | None = None
    event_type: str | None = None


class PaginatedWebhookEvents(BaseModel):
    items: list[WebhookEventRead]
    total: int = Field(description="Total de registros")
    page: int = Field(ge=1, description="Página atual")
    page_size: int = Field(ge=1, description="Itens por página")
    total_pages: int = Field(ge=0, description="Total de páginas")

    model_config = ConfigDict(from_attributes=True)
