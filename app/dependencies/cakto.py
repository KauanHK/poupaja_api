"""Dependências para o módulo Cakto."""

from typing import Annotated

from fastapi import Depends

from app.dependencies.db import DBSession
from app.dependencies.auth import (
    BotOrAdminUserDep,
    BotOrUserDep,
)
from app.repositories.payments import PaymentRepository
from app.repositories.payment_reminders import PaymentReminderRepository
from app.services.payments import PaymentService
from app.services.payment_reminders import PaymentReminderService
from app.schemas.payments import PaymentCreate
from app.schemas.payment_reminders import PaymentReminderCreate


# ============================================================================
# Repositories
# ============================================================================


def get_payment_repository(db: DBSession) -> PaymentRepository:
    """Factory para criar PaymentRepository."""
    return PaymentRepository(db)


def get_payment_reminder_repository(db: DBSession) -> PaymentReminderRepository:
    """Factory para criar PaymentReminderRepository."""
    return PaymentReminderRepository(db)


# ============================================================================
# Services
# ============================================================================


def get_payment_reminder_service(
    reminder_repo: PaymentReminderRepository = Depends(get_payment_reminder_repository),
    payment_repo: PaymentRepository = Depends(get_payment_repository),
) -> PaymentReminderService:
    """Factory para criar PaymentReminderService."""
    return PaymentReminderService(reminder_repo, payment_repo)


def get_payment_service(
    payment_repo: PaymentRepository = Depends(get_payment_repository),
    reminder_service: PaymentReminderService = Depends(get_payment_reminder_service),
) -> PaymentService:
    """Factory para criar PaymentService."""
    return PaymentService(
        payment_repo=payment_repo,
        reminder_service=reminder_service,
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


def get_bot_or_user_payment_reminder_service(
    _: BotOrUserDep,
    service: PaymentReminderService = Depends(get_payment_reminder_service),
) -> PaymentReminderService:
    """Factory para criar PaymentReminderService para bots ou usuários logados."""
    return service


def get_bot_or_admin_payment_reminder_service(
    _: BotOrAdminUserDep,
    service: PaymentReminderService = Depends(get_payment_reminder_service),
) -> PaymentReminderService:
    """Factory para criar PaymentReminderService para bots ou administradores."""
    return service


# ============================================================================
# Annotated Types
# ============================================================================

PaymentServiceDep = Annotated[PaymentService, Depends(get_payment_service)]

PaymentReminderServiceDep = Annotated[
    PaymentReminderService,
    Depends(get_payment_reminder_service),
]

BotOrUserPaymentServiceDep = Annotated[
    PaymentService,
    Depends(get_bot_or_user_payment_service),
]

BotOrAdminPaymentServiceDep = Annotated[
    PaymentService,
    Depends(get_bot_or_admin_payment_service),
]

BotOrUserPaymentReminderServiceDep = Annotated[
    PaymentReminderService,
    Depends(get_bot_or_user_payment_reminder_service),
]

BotOrAdminPaymentReminderServiceDep = Annotated[
    PaymentReminderService,
    Depends(get_bot_or_admin_payment_reminder_service),
]

# ============================================================================
# Request Data Validation
# ============================================================================


def get_payment_create(
    data: PaymentCreate,
) -> PaymentCreate:
    """Valida dados de criação de pagamento."""
    return data


def get_payment_reminder_create(
    data: PaymentReminderCreate,
) -> PaymentReminderCreate:
    """Valida dados de criação de lembrete de pagamento."""
    return data


PaymentCreateDep = Annotated[PaymentCreate, Depends(get_payment_create)]
PaymentReminderCreateDep = Annotated[
    PaymentReminderCreate,
    Depends(get_payment_reminder_create),
]
