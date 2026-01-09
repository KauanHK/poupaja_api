from datetime import datetime, timezone
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, BigInteger, Index, Boolean, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.cakto.payments import Payment


class PaymentReminder(Base):
    """Modelo de lembretes de pagamento enviados."""

    __tablename__ = "payment_reminders"

    __table_args__ = (Index("idx_reminder_sent", "sent_at"),)

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, index=True)

    payment_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("payments.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="ID do pagamento",
    )

    success: Mapped[bool] = mapped_column(
        Boolean, default=True, nullable=False, comment="Se o envio foi bem sucedido"
    )

    error_message: Mapped[str | None] = mapped_column(
        Text, comment="Mensagem de erro caso o envio falhe"
    )

    sent_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
        comment="Data/hora do envio",
    )

    # Relacionamento
    payment: Mapped["Payment"] = relationship(
        "Payment", back_populates="reminders", lazy="select"
    )

    def __repr__(self) -> str:
        return f"<PaymentReminder(id={self.id}, payment_id={self.payment_id})>"
