from datetime import datetime
from typing import List, Optional

from sqlalchemy import String, Text, Boolean, func, BigInteger
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.transactions import Transaction
from app.models.scheduled_payments import ScheduledPayment


class User(Base):
    __tablename__ = 'users'

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, index=True)
    
    name: Mapped[str] = mapped_column(String(255))
    phone: Mapped[str] = mapped_column(String(20), unique=True, index=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    
    password_hash: Mapped[str] = mapped_column(Text)
    
    is_admin: Mapped[bool] = mapped_column(Boolean, default=False)
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    
    expiration: Mapped[Optional[datetime]] = mapped_column(insert_default=None)
    last_login: Mapped[Optional[datetime]] = mapped_column(insert_default=None)

    created_at: Mapped[datetime] = mapped_column(
        server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        server_default=func.now(), 
        onupdate=func.now()
    )

    transactions: Mapped[List[Transaction]] = relationship(
        'Transaction', 
        back_populates='user',
        lazy='selectin' 
    )
    
    scheduled_payments: Mapped[List[ScheduledPayment]] = relationship(
        'ScheduledPayment', 
        back_populates='user',
        lazy='selectin'
    )

    def __repr__(self) -> str:
        return f"<User(id={self.id}, email='{self.email}', active={self.is_active})>"
