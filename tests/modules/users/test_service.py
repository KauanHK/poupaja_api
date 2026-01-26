"""
Testes do serviço de usuários.
"""

from datetime import datetime, timedelta, timezone

import pytest
from unittest.mock import AsyncMock

from app.core.exceptions import InvalidSearchCriteria
from app.modules.users.service import UserService
from app.modules.users.model import User
from app.modules.users.schemas import (
    UserRead,
    UserUpdate,
    UserPaginated,
    QueryUsers,
    UserSearchParams,
)


@pytest.fixture
def user():
    now = datetime.now(timezone.utc)
    return User(
        id=2,
        username="testuser",
        phone="11999999999",
        email="test@example.com",
        doc_type="cpf",
        doc_number="12345678900",
        password_hash="hashedpassword",
        expiration=now + timedelta(days=30),
        created_at=now,
        updated_at=now,
        is_active=True,
        is_admin=False,
        is_verified=True,
        is_premium=False,
    )


@pytest.fixture
def user_repo_mock():
    repo = AsyncMock()
    return repo


@pytest.fixture
def service(user_repo_mock):
    return UserService(
        uow=AsyncMock(),
        user_repo=user_repo_mock
    )


async def test_paginate_returns_paginated_users(service, user_repo_mock, user):
    user_repo_mock.count.return_value = 1
    user_repo_mock.fetch_page.return_value = [user]

    filters = QueryUsers()

    result = await service.paginate(filters=filters, page=1, page_size=10)

    assert isinstance(result, UserPaginated)
    assert result.total == 1
    assert len(result.items) == 1
    assert isinstance(result.items[0], UserRead)

    user_repo_mock.count.assert_awaited_once()
    user_repo_mock.fetch_page.assert_awaited_once()


async def test_get_by_id_success(service, user_repo_mock, user):
    user_repo_mock.get_by_id.return_value = user

    result = await service.get_by_id(1)

    assert isinstance(result, User)
    assert result.id == user.id

    user_repo_mock.get_by_id.assert_awaited_once_with(1)


async def test_find_by_email(service, user_repo_mock, user):
    user_repo_mock.get_by_email.return_value = user

    search = UserSearchParams(email="test@example.com")

    result = await service.find(search)

    assert isinstance(result, User)
    assert result.email == user.email

    user_repo_mock.get_by_email.assert_awaited_once_with("test@example.com")


async def test_find_by_phone(service, user_repo_mock, user):
    user_repo_mock.get_by_phone.return_value = user

    search = UserSearchParams(phone="11999999999")

    result = await service.find(search)

    assert result.phone == user.phone
    user_repo_mock.get_by_phone.assert_awaited_once_with("11999999999")


async def test_find_without_params_raises_error(service):

    with pytest.raises(InvalidSearchCriteria):
        UserSearchParams() 


def test_find_with_both_params_raises_error(service):

    with pytest.raises(InvalidSearchCriteria):
        UserSearchParams(
            email="test@example.com",
            phone="11999999999"
        )


async def test_update_user(service, user_repo_mock, user):
    user_repo_mock.update.return_value = user

    update_data = UserUpdate(email="new@example.com")

    result = await service.update(user=user, user_update=update_data)

    assert isinstance(result, User)
    assert result.email == "new@example.com"

    user_repo_mock.update.assert_awaited_once_with(user=user)


async def test_delete_user(service, user_repo_mock, user):
    await service.delete(user)

    user_repo_mock.delete.assert_awaited_once_with(user)
