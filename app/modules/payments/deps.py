"""Dependências para o módulo Cakto."""

from typing import Annotated

from fastapi import Depends

from app.db.deps import DBSession
from app.modules.auth.deps import (
    BotOrAdminUserDep,
    BotOrUserDep,
)
from app.modules.payments.repository import PaymentRepository
from app.modules.payments.service import PaymentService
from app.modules.payments.schemas import PaymentCreate


# ============================================================================
# Repositories
# ============================================================================


def get_payment_repository(db: DBSession) -> PaymentRepository:
    """Factory para criar PaymentRepository."""
    return PaymentRepository(db)


# ============================================================================
# Services
# ============================================================================


def get_payment_service(
    payment_repo: PaymentRepository = Depends(get_payment_repository),
) -> PaymentService:
    """Factory para criar PaymentService."""
    return PaymentService(
        payment_repo=payment_repo,
    )


# ============================================================================
# Authenticated Services
# ============================================================================


def get_bot_or_user_payment_service(
    _: BotOrUserDep,
    payment_service: PaymentService = Depends(get_payment_service),
) -> PaymentService:
    """Factory para criar PaymentService para bots ou usuários logados."""
    return payment_service


def get_bot_or_admin_payment_service(
    _: BotOrAdminUserDep,
    payment_service: PaymentService = Depends(get_payment_service),
) -> PaymentService:
    """Factory para criar PaymentService para bots ou administradores."""
    return payment_service


# ============================================================================
# Annotated Types
# ============================================================================

PaymentServiceDep = Annotated[PaymentService, Depends(get_payment_service)]

BotOrUserPaymentServiceDep = Annotated[
    PaymentService,
    Depends(get_bot_or_user_payment_service),
]

BotOrAdminPaymentServiceDep = Annotated[
    PaymentService,
    Depends(get_bot_or_admin_payment_service),
]

# ============================================================================
# Request Data Validation
# ============================================================================


def get_payment_create(
    data: PaymentCreate,
) -> PaymentCreate:
    """Valida dados de criação de pagamento."""
    return data


PaymentCreateDep = Annotated[PaymentCreate, Depends(get_payment_create)]
