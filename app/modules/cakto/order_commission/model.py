from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import String, Numeric, DateTime, ForeignKey, BigInteger
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func

from app.db.base import Base

if TYPE_CHECKING:
    from app.modules.cakto.order import Order


class OrderCommission(Base):
    """Comissões do pedido (afiliados, produtores, etc)."""

    __tablename__ = "cakto_order_commissions"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, index=True)
    order_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("cakto_orders.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    user_email: Mapped[str] = mapped_column(String(255), nullable=False)
    amount: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    percentage: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False)
    commission_type: Mapped[str] = mapped_column(String(50), nullable=False)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    # Relationships
    order: Mapped["Order"] = relationship("Order", back_populates="commissions")

    def __repr__(self) -> str:
        return f"<OrderCommission(id={self.id}, order_id={self.order_id}, type='{self.commission_type}', amount={self.amount})>"
