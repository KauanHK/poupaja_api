"""Unit tests para ScheduledPaymentService."""

import pytest
from datetime import datetime, timezone, timedelta
from unittest.mock import AsyncMock

from app.modules.scheduled_payments.service import ScheduledPaymentService
from app.modules.scheduled_payments.schemas import QueryScheduledPayments
from app.common.paginator import PaginatedResponse


@pytest.fixture
def mock_repo():
    """Mock do ScheduledPaymentRepository."""
    return AsyncMock()


@pytest.fixture
def service(mock_repo):
    """Service com mock de repository."""
    return ScheduledPaymentService(scheduled_payment_repo=mock_repo)


@pytest.mark.asyncio
async def test_paginate(service, mock_repo):
    """Test paginate chama repository.fetch_page."""
    expected = PaginatedResponse(items=[], total=0)
    mock_repo.fetch_page.return_value = expected

    result = await service.paginate(skip=0, limit=10)

    assert result == expected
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
async def test_get_user(service, mock_repo):
    """Test get_user chama repository.get_by_user_and_id."""
    mock_sp = AsyncMock()
    mock_sp.id = 1
    mock_sp.user_id = 1
    mock_repo.get_by_user_and_id.return_value = mock_sp

    result = await service.get_user(user_id=1, sp_id=1)

    assert result.id == 1
    mock_repo.get_by_user_and_id.assert_called_once_with(1, 1)


@pytest.mark.asyncio
async def test_create(service, mock_repo):
    """Test create chama repository.create."""
    mock_sp = AsyncMock()
    mock_sp.id = 1
    mock_repo.create.return_value = mock_sp

    from app.modules.scheduled_payments.schemas import ScheduledPaymentCreate

    sp_in = ScheduledPaymentCreate(
        user_id=1,
        amount=100.00,
        description="Test",
        due_date=datetime.now(timezone.utc) + timedelta(days=30),
    )

    result = await service.create(sp_in)

    assert result.id == 1
    mock_repo.create.assert_called_once()


@pytest.mark.asyncio
async def test_update(service, mock_repo):
    """Test update chama repository.update."""
    mock_sp = AsyncMock()
    mock_sp.id = 1
    mock_repo.update.return_value = mock_sp

    result = await service.update(sp=mock_sp, amount=200.00)

    assert result.id == 1
    mock_repo.update.assert_called_once()


@pytest.mark.asyncio
async def test_delete(service, mock_repo):
    """Test delete chama repository.delete."""
    mock_sp = AsyncMock()

    await service.delete(mock_sp)

    mock_repo.delete.assert_called_once_with(mock_sp)
