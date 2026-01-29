"""Unit tests para ScheduledPaymentRepository."""

from decimal import Decimal
import pytest
from datetime import datetime, timezone, timedelta

from app.core.exceptions import NotFound
from app.modules.scheduled_payments.repository import ScheduledPaymentRepository
from app.modules.scheduled_payments.schemas import (
    QueryScheduledPayments,
    ScheduledPaymentCreate,
)


@pytest.mark.asyncio
async def test_create_scheduled_payment(
    scheduled_payment_repo: ScheduledPaymentRepository, user_factory
):
    """Test criar um pagamento agendado."""
    user = await user_factory(id=1)
    due_date = datetime.now(timezone.utc) + timedelta(days=30)

    sp = await scheduled_payment_repo.create(
        ScheduledPaymentCreate(
            user_id=user.id,
            amount=Decimal("150.00"),
            description="Conta de luz",
            due_date=due_date,
        ),
    )

    assert sp.id is not None
    assert sp.user_id == user.id
    assert sp.amount == Decimal("150.00")
    assert sp.description == "Conta de luz"


@pytest.mark.asyncio
async def test_get_by_id(
    scheduled_payment_repo: ScheduledPaymentRepository, user_factory
):
    """Test obter pagamento agendado pelo ID."""
    user = await user_factory(id=1)
    due_date = datetime.now(timezone.utc) + timedelta(days=30)

    sp = await scheduled_payment_repo.create(
        ScheduledPaymentCreate(
            user_id=user.id,
            amount=Decimal("200.00"),
            description="Internet",
            due_date=due_date,
        ),
    )

    found = await scheduled_payment_repo.get_by_id(sp.id)
    assert found.id == sp.id
    assert found.description == "Internet"


@pytest.mark.asyncio
async def test_get_by_id_not_found(scheduled_payment_repo: ScheduledPaymentRepository):
    """Test obter pagamento agendado inexistente."""
    with pytest.raises(NotFound):
        await scheduled_payment_repo.get_by_id(99999)


@pytest.mark.asyncio
async def test_get_by_user_and_id(
    scheduled_payment_repo: ScheduledPaymentRepository, user_factory
):
    """Test obter pagamento agendado por usuário e ID."""
    user = await user_factory(id=1)
    due_date = datetime.now(timezone.utc) + timedelta(days=30)

    sp = await scheduled_payment_repo.create(
        ScheduledPaymentCreate(
            user_id=user.id,
            amount=Decimal("150.00"),
            description="Conta de luz",
            due_date=due_date,
        ),
    )

    found = await scheduled_payment_repo.get_by_user_and_id(user.id, sp.id)
    assert found.id == sp.id
    assert found.user_id == user.id


@pytest.mark.asyncio
async def test_get_by_user_and_id_wrong_user(
    scheduled_payment_repo: ScheduledPaymentRepository, user_factory
):
    """Test obter pagamento agendado com usuário diferente."""
    user1 = await user_factory(id=1)
    user2 = await user_factory(id=2)
    due_date = datetime.now(timezone.utc) + timedelta(days=30)

    sp = await scheduled_payment_repo.create(
        ScheduledPaymentCreate(
            user_id=user1.id,
            amount=Decimal("150.00"),
            description="Conta de luz",
            due_date=due_date,
        ),
    )

    with pytest.raises(NotFound):
        await scheduled_payment_repo.get_by_user_and_id(user2.id, sp.id)


@pytest.mark.asyncio
async def test_update_scheduled_payment(
    scheduled_payment_repo: ScheduledPaymentRepository, user_factory
):
    """Test atualizar um pagamento agendado."""
    user = await user_factory(id=1)
    due_date = datetime.now(timezone.utc) + timedelta(days=30)

    sp = await scheduled_payment_repo.create(
        ScheduledPaymentCreate(
            user_id=user.id,
            amount=Decimal("150.00"),
            description="Conta de luz",
            due_date=due_date,
        ),
    )

    new_due_date = due_date + timedelta(days=5)
    updated = await scheduled_payment_repo.update(
        sp=sp,
        amount=150.00,
        description="Atualizado",
        due_date=new_due_date,
    )

    assert float(updated.amount) == 150.00
    assert updated.description == "Atualizado"


@pytest.mark.asyncio
async def test_delete_scheduled_payment(
    scheduled_payment_repo: ScheduledPaymentRepository, user_factory
):
    """Test deletar um pagamento agendado."""
    user = await user_factory(id=1)
    due_date = datetime.now(timezone.utc) + timedelta(days=30)

    sp = await scheduled_payment_repo.create(
        sp_in=ScheduledPaymentCreate(
            user_id=user.id,
            amount=Decimal("100.00"),
            description="A deletar",
            due_date=due_date,
        )
    )

    await scheduled_payment_repo.delete(sp)

    with pytest.raises(NotFound):
        await scheduled_payment_repo.get_by_id(sp.id)


@pytest.mark.asyncio
async def test_fetch_page_empty(scheduled_payment_repo: ScheduledPaymentRepository):
    """Test buscar página vazia."""
    result = await scheduled_payment_repo.fetch_page(
        page=1,
        page_size=10,
    )

    assert len(result) == 0


@pytest.mark.asyncio
async def test_fetch_page_with_pagination(
    scheduled_payment_repo: ScheduledPaymentRepository, user_factory
):
    """Test buscar página com paginação."""
    user = await user_factory(id=1)
    due_date = datetime.now(timezone.utc) + timedelta(days=30)

    for i in range(15):
        await scheduled_payment_repo.create(
            sp_in=ScheduledPaymentCreate(
                user_id=user.id,
                amount=Decimal("100.00") + Decimal(i),
                description=f"Pagamento {i}",
                due_date=due_date + timedelta(days=i),
            ),
        )

    result = await scheduled_payment_repo.fetch_page(page=1, page_size=10)

    assert len(result) == 10


@pytest.mark.asyncio
async def test_count(scheduled_payment_repo: ScheduledPaymentRepository, user_factory):
    """Test contar pagamentos agendados."""
    user = await user_factory(id=1)
    due_date = datetime.now(timezone.utc) + timedelta(days=30)

    for i in range(5):
        await scheduled_payment_repo.create(
            sp_in=ScheduledPaymentCreate(
                user_id=user.id,
                amount=Decimal("100.00") + Decimal(i),
                description=f"Pagamento {i}",
                due_date=due_date + timedelta(days=i),
            ),
        )

    await scheduled_payment_repo.create(
        sp_in=ScheduledPaymentCreate(
            user_id=user.id,
            amount=Decimal("150.00"),
            description="Conta de luz",
            due_date=due_date,
        ),
    )

    count = await scheduled_payment_repo.count()
    assert count == 6


@pytest.mark.asyncio
async def test_fetch_page_with_user_filter(
    scheduled_payment_repo: ScheduledPaymentRepository,
    user_factory,
    auth_repo,
):
    """Test buscar página com filtro de usuário."""

    user1 = await user_factory(id=10)
    user2 = await user_factory(id=20)

    await auth_repo.register(user1)
    await auth_repo.register(user2)

    due_date = datetime.now(timezone.utc) + timedelta(days=30)

    for i in range(3):
        await scheduled_payment_repo.create(
            sp_in=ScheduledPaymentCreate(
                user_id=user1.id,
                amount=Decimal("100.00"),
                description=f"User1 - Pagamento {i}",
                due_date=due_date + timedelta(days=i),
            ),
        )

    for i in range(2):
        await scheduled_payment_repo.create(
            sp_in=ScheduledPaymentCreate(
                user_id=user2.id,
                amount=Decimal("100.00"),
                description=f"User2 - Pagamento {i}",
                due_date=due_date + timedelta(days=i),
            ),
        )

    sp = await scheduled_payment_repo.create(
        sp_in=ScheduledPaymentCreate(
            user_id=user1.id,
            amount=Decimal("150.00"),
            description="Conta de luz",
            due_date=due_date,
        ),
    )

    filters = QueryScheduledPayments(user_id=user1.id)
    result = await scheduled_payment_repo.fetch_page(
        page=1, page_size=10, filters=filters
    )

    assert len(result) == 4
    assert all(item.user_id == user1.id for item in result)
