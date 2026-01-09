from datetime import datetime, timezone
from enum import Enum
from typing import TYPE_CHECKING

from sqlalchemy import String, Numeric, DateTime, ForeignKey, BigInteger, Index, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.users import User
    from app.models.cakto.payment_reminders import PaymentReminder


class PaymentStatus(str, Enum):
    """Status possíveis de um pagamento."""

    PIX_GERADO = "pix_gerado"
    PURCHASE_APPROVED = "purchase_approved"
    REFUNDED = "refund"


class Payment(Base):
    """Modelo de pagamentos de assinatura do sistema."""

    __tablename__ = "payments"

    __table_args__ = (
        Index("idx_payment_status_expires", "status", "expires_at"),
        Index("idx_payment_user_status", "user_id", "status"),
        Index("idx_payment_created", "created_at"),
    )

    # Primary Key
    id: Mapped[int] = mapped_column(
        BigInteger, primary_key=True, index=True, comment="ID único do pagamento"
    )

    # Foreign Key
    user_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="ID do usuário que fez o pagamento",
    )

    # Status: Último evento da Cakto
    status: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        index=True,
        comment="Status atual do pagamento",
    )

    # Valores
    amount: Mapped[float] = mapped_column(
        Numeric(10, 2), nullable=False, comment="Valor do pagamento em reais"
    )

    pix_qr_code: Mapped[str | None] = mapped_column(Text, comment="QR Code do PIX")

    # Timestamps
    expires_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        index=True,
        comment="Data de expiração do código PIX (geralmente 24h após criação)",
    )

    paid_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        comment="Data em que o pagamento foi confirmado pelo gateway",
    )

    refunded_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), comment="Data em que o pagamento foi reembolsado"
    )

    reminded_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), comment="Data do último lembrete enviado"
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
        comment="Data de criação do pagamento",
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
        comment="Data da última atualização",
    )

    # Relacionamentos
    user: Mapped["User"] = relationship(
        "User", back_populates="payments", lazy="select"
    )

    reminders: Mapped[list["PaymentReminder"]] = relationship(
        "PaymentReminder",
        back_populates="payment",
        lazy="select",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    def __repr__(self) -> str:
        return (
            f"<Payment(id={self.id}, user_id={self.user_id}, "
            f"status={self.status}, amount=R${self.amount})>"
        )
