from datetime import datetime, timezone
from typing import TYPE_CHECKING

from sqlalchemy import String, Text, Boolean, func, BigInteger, DateTime, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.modules.transactions.model import Transaction
    from app.modules.scheduled_payments.model import ScheduledPayment
    from app.modules.payments.model import Payment
    from app.modules.cakto.model import Customer, Order


class User(Base):
    """Modelo de usuário do sistema."""

    __tablename__ = "users"

    # Índices compostos para melhor performance
    __table_args__ = (
        Index("idx_user_email_active", "email", "is_active"),
        Index("idx_user_phone_active", "phone", "is_active"),
        Index("idx_user_premium_expiration", "is_premium", "expiration"),
    )

    # Primary Key
    id: Mapped[int] = mapped_column(
        BigInteger, primary_key=True, index=True, comment="ID único do usuário"
    )

    # Informações pessoais
    name: Mapped[str] = mapped_column(String(255), comment="Nome completo do usuário")

    phone: Mapped[str] = mapped_column(
        String(20),
        unique=True,
        index=True,
        comment="Telefone único do usuário (com DDD)",
    )

    email: Mapped[str] = mapped_column(
        String(255), unique=True, index=True, comment="Email único do usuário"
    )

    # Segurança
    password_hash: Mapped[str] = mapped_column(Text, comment="Hash bcrypt da senha")

    # Flags de controle
    is_admin: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        server_default="false",
        nullable=False,
        comment="Indica se o usuário tem privilégios de administrador",
    )

    is_verified: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        server_default="false",
        nullable=False,
        index=True,
        comment="Indica se o email foi verificado",
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        server_default="true",
        nullable=False,
        index=True,
        comment="Indica se a conta está ativa",
    )

    is_premium: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        server_default="false",
        nullable=False,
        index=True,
        comment="Indica se o usuário tem plano premium ativo",
    )

    # Timestamps
    last_login: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), default=None, comment="Último login do usuário"
    )

    expiration: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        index=True,
        comment="Data de expiração do plano",
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
        comment="Data de criação do registro",
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
        comment="Data da última atualização",
    )

    # Relacionamentos - use lazy='select' por padrão, não 'selectin'
    transactions: Mapped[list[Transaction]] = relationship(
        "Transaction",
        back_populates="user",
        lazy="select",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    scheduled_payments: Mapped[list["ScheduledPayment"]] = relationship(
        "ScheduledPayment",
        back_populates="user",
        lazy="select",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    payments: Mapped[list["Payment"]] = relationship(
        "Payment",
        back_populates="user",
        lazy="select",
        cascade="all, delete-orphan",
        passive_deletes=True,
        order_by="Payment.created_at.desc()",
    )

    # Relacionamentos Cakto
    cakto_customer: Mapped["Customer | None"] = relationship(
        "Customer",
        back_populates="user",
        lazy="select",
        cascade="all, delete-orphan",
        passive_deletes=True,
        uselist=False,
    )

    cakto_orders: Mapped[list["Order"]] = relationship(
        "Order",
        back_populates="user",
        lazy="select",
        cascade="all, delete-orphan",
        passive_deletes=True,
        order_by="Order.created_at.desc()",
    )

    def __repr__(self) -> str:
        return (
            f"<User(id={self.id}, email='{self.email}', "
            f"active={self.is_active}, premium={self.is_premium})>"
        )

    @property
    def is_premium_active(self) -> bool:
        """Verifica se o plano premium está ativo e não expirado."""

        if not self.is_premium:
            return False

        if not self.is_active:
            return False

        return datetime.now(timezone.utc) < self.expiration

    @property
    def days_until_expiration(self) -> int | None:
        """Retorna quantos dias faltam para expirar o premium."""
        if not self.is_premium or self.expiration is None:
            return None

        delta = self.expiration - datetime.now(timezone.utc)
        return max(0, delta.days)

    def deactivate(self) -> None:
        """Desativa a conta do usuário."""
        self.is_active = False

    def activate(self) -> None:
        """Ativa a conta do usuário."""
        self.is_active = True

    def update_last_login(self) -> None:
        """Atualiza o timestamp do último login."""
        self.last_login = datetime.now(timezone.utc)
