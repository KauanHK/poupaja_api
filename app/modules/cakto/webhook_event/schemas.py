"""Schemas Pydantic para WebhookEvent."""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict


class WebhookEventRead(BaseModel):
    """Schema de leitura de evento de webhook."""

    id: int
    provider: str
    event_type: str
    external_order_id: str
    idempotency_key: str
    processed: bool
    error_count: int
    last_error: Optional[str]
    received_at: datetime
    processed_at: Optional[datetime]

    model_config = ConfigDict(from_attributes=True)


class WebhookResponse(BaseModel):
    """Resposta do webhook."""

    success: bool
    message: str
    order_id: Optional[int] = None
    event_id: Optional[int] = None
