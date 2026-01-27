"""
Fixtures para testes do módulo de transactions.
"""

from datetime import datetime, timezone, timedelta
import uuid

from faker import Faker
import pytest

from app.modules.auth.repository import AuthRepository
from app.modules.transactions.model import Transaction
from app.modules.users.model import User
from app.modules.categories.model import TransactionCategory
from app.utils.hashing import hash_password
from app.modules.scheduled_payments.model import ScheduledPayment
from app.modules.scheduled_payments.repository import ScheduledPaymentRepository
from app.modules.scheduled_payments.service import ScheduledPaymentService
from app.db.uow import UnitOfWork


@pytest.fixture
async def transaction_factory(db_session, user_factory, category_factory):
    """Factory para criar transações de teste."""

    async def _create_transaction(
        user_id: int | None = None,
        category_id: int | None = None,
        amount: float = 100.0,
        type: str = "expense",
        description: str = "Test transaction",
        **kwargs,
    ):
        # Criar usuário de teste se não fornecido
        if user_id is None:
            user = await user_factory()
            db_session.add(user)
            await db_session.flush()
            user_id = user.id

        # Criar categoria de teste se não fornecida
        if category_id is None:
            category = await category_factory(type=type)
            db_session.add(category)
            await db_session.flush()
            category_id = category.id

        transaction = Transaction(
            user_id=user_id,
            category_id=category_id,
            amount=amount,
            type=type,
            description=description,
            transaction_date=kwargs.get(
                "transaction_date", datetime.now(timezone.utc).date()
            ),
            **{k: v for k, v in kwargs.items() if k != "transaction_date"},
        )
        return transaction

    return _create_transaction


@pytest.fixture(scope="module")
async def default_password_hash():
    return await hash_password("securepassword")


@pytest.fixture
def user_factory(default_password_hash):
    async def factory(**kwargs):
        faker = Faker("pt_BR")

        password = kwargs.pop("password", None)
        if password is not None:
            password_hash = await hash_password(password)
        else:
            password_hash = default_password_hash

        user = User(
            username=faker.name(),
            phone=faker.phone_number(),
            email=faker.email(),
            doc_type="cpf",
            doc_number=faker.cpf(),
            password_hash=password_hash,
            expiration=datetime.now(timezone.utc) + timedelta(days=30),
        )
        for key, value in kwargs.items():
            setattr(user, key, value)

        return user

    return factory


@pytest.fixture
async def category_factory(db_session):
    """Factory para criar categorias de teste."""
    counter = 0

    async def _create_category(
        name: str | None = None, type: str = "expense", **kwargs
    ):
        nonlocal counter
        counter += 1

        category = TransactionCategory(
            name=name or f"Test Category {uuid.uuid4().hex[:8]}", type=type, **kwargs
        )
        return category

    return _create_category


@pytest.fixture
async def scheduled_payment_factory(db_session, user_factory):
    """Factory para criar pagamentos agendados de teste."""
    counter = 0

    async def _create_scheduled_payment(
        user_id: int | None = None,
        amount: float = 100.0,
        description: str = "Test scheduled payment",
        due_date=None,
        **kwargs,
    ):
        nonlocal counter
        counter += 1

        # Criar usuário de teste se não fornecido
        if user_id is None:
            user = await user_factory()
            db_session.add(user)
            await db_session.flush()
            user_id = user.id

        if due_date is None:
            due_date = datetime.now(timezone.utc) + timedelta(days=30)

        scheduled_payment = ScheduledPayment(
            user_id=user_id,
            amount=amount,
            description=description,
            due_date=due_date,
            **kwargs,
        )
        return scheduled_payment

    return _create_scheduled_payment


@pytest.fixture
def uow(db_session) -> UnitOfWork:
    """UnitOfWork para testes."""
    return UnitOfWork(session=db_session)


@pytest.fixture
async def scheduled_payment_repo(db_session):
    """Repository para testes de ScheduledPayment."""
    
    return ScheduledPaymentRepository(session=db_session)


@pytest.fixture
async def scheduled_payment_service(uow, scheduled_payment_repo):
    """Service para testes de ScheduledPayment."""
    return ScheduledPaymentService(
        uow=uow,
        repository=scheduled_payment_repo
    )


@pytest.fixture
async def auth_repo(db_session):
    """Repository para testes de Auth."""
    return AuthRepository(session=db_session)
