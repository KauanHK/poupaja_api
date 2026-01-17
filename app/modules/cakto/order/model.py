from datetime import datetime
from decimal import Decimal
from typing import Optional, TYPE_CHECKING

from sqlalchemy import String, Numeric, DateTime, ForeignKey, BigInteger
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func

from app.db.base import Base
from app.modules.cakto.types import OrderStatus

if TYPE_CHECKING:
    from app.modules.users.model import User
    from app.modules.cakto.customer import Customer
    from app.modules.cakto.payment import Payment
    from app.modules.cakto.order_commission import OrderCommission
    from app.modules.cakto.order_status_history import OrderStatusHistory


class Order(Base):
    """Pedido/Compra da Cakto."""

    __tablename__ = "cakto_orders"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, index=True)
    user_id: Mapped[Optional[int]] = mapped_column(
        BigInteger,
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    customer_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("cakto_customers.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    # IDs externos da Cakto
    external_order_id: Mapped[str] = mapped_column(
        String(100), nullable=False, unique=True, index=True
    )
    ref_id: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    checkout_id: Mapped[int] = mapped_column(BigInteger, nullable=False)

    # Produto e Oferta
    offer_id: Mapped[str] = mapped_column(String(50), nullable=False)
    offer_name: Mapped[str] = mapped_column(String(255), nullable=False)
    product_id: Mapped[str] = mapped_column(String(100), nullable=False)
    product_name: Mapped[str] = mapped_column(String(255), nullable=False)

    # Valores
    base_amount: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    discount_amount: Mapped[Decimal] = mapped_column(
        Numeric(10, 2), nullable=False, default=0
    )
    final_amount: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)

    # Outros dados
    coupon_code: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    subscription_id: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    status: Mapped[str] = mapped_column(
        String(20), nullable=False, default=OrderStatus.PENDING, index=True
    )

    # UTMs
    utm_source: Mapped[Optional[str]] = mapped_column(
        String(100), nullable=True, index=True
    )
    utm_medium: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    utm_campaign: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    utm_term: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    utm_content: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    # Datas
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now(), index=True
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )
    paid_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    refunded_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    canceled_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    # Relationships
    user: Mapped[Optional["User"]] = relationship("User", back_populates="cakto_orders")
    customer: Mapped["Customer"] = relationship("Customer", back_populates="orders")
    payment: Mapped[Optional["Payment"]] = relationship(
        "Payment", back_populates="order", uselist=False
    )
    commissions: Mapped[list["OrderCommission"]] = relationship(
        "OrderCommission", back_populates="order"
    )
    status_history: Mapped[list["OrderStatusHistory"]] = relationship(
        "OrderStatusHistory", back_populates="order"
    )

    def __repr__(self) -> str:
        return f"<Order(id={self.id}, external_id='{self.external_order_id}', status='{self.status}')>"
