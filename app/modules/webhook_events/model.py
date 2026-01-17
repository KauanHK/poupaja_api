import enum
from datetime import datetime, timezone

from sqlalchemy import (
    BigInteger,
    String,
    Boolean,
    DateTime,
    JSON,
    Enum as SAEnum,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base


class Provider(str, enum.Enum):
    CAKTO = "cakto"


class WebhookEvent(Base):
    __tablename__ = "webhook_events"

    id: Mapped[int] = mapped_column(
        BigInteger,
        primary_key=True,
        index=True,
        comment="ID único do evento de webhook",
    )

    provider: Mapped[Provider] = mapped_column(
        SAEnum(Provider), nullable=False, default=Provider.CAKTO
    )

    event_type: Mapped[str] = mapped_column(String(255), nullable=False)

    external_event_id: Mapped[str] = mapped_column(
        String(255), nullable=False
    )

    payload: Mapped[dict] = mapped_column(JSON, nullable=False)
    processed: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    received_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now(),
    )

    def __repr__(self):
        return f"<WebhookEvent(id={self.id}, provider={self.provider.value}, event_type={self.event_type})>"
