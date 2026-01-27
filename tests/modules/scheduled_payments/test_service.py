"""Unit tests para ScheduledPaymentService."""

from decimal import Decimal
import pytest
from datetime import datetime, timezone, timedelta
from unittest.mock import AsyncMock

from app.modules.scheduled_payments.service import ScheduledPaymentService
from app.modules.scheduled_payments.schemas import ScheduledPaymentsPaginated


@pytest.fixture
def mock_repo():
    """Mock do ScheduledPaymentRepository."""
    return AsyncMock()


@pytest.fixture
def service(mock_repo):
    """Service com mock de repository."""
    return ScheduledPaymentService(
        uow=AsyncMock(),
        repository=mock_repo
    )


@pytest.mark.asyncio
async def test_paginate(service, mock_repo):
    """Test paginate chama repository.fetch_page."""
    expected = []
    mock_repo.fetch_page.return_value = expected

    result = await service.paginate(page=1, page_size=10)

    assert result.items == expected
    mock_repo.fetch_page.assert_called_once()


@pytest.mark.asyncio
async def test_get(service, mock_repo):
    """Test get chama repository.get_by_id."""
    mock_sp = AsyncMock()
    mock_sp.id = 1
    mock_repo.get_by_id.return_value = mock_sp

    result = await service.get(1)

    assert result.id == 1
    mock_repo.get_by_id.assert_called_once_with(1)


@pytest.mark.asyncio
async def test_create(service, mock_repo):
    """Test create chama repository.create."""
    mock_sp = AsyncMock()
    mock_sp.id = 1
    mock_repo.create.return_value = mock_sp

    from app.modules.scheduled_payments.schemas import ScheduledPaymentCreate

    sp_in = ScheduledPaymentCreate(
        user_id=1,
        amount=Decimal("100.00"),
        description="Test",
        due_date=datetime.now(timezone.utc) + timedelta(days=30),
    )

    result = await service.create(sp_in)

    assert result.id == 1
    mock_repo.create.assert_called_once()


@pytest.mark.asyncio
async def test_delete(service, mock_repo):
    """Test delete chama repository.delete."""
    mock_sp = AsyncMock()

    await service.delete(mock_sp)

    mock_repo.delete.assert_called_once_with(mock_sp)
