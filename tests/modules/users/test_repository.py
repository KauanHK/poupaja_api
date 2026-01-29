"""
Testes para o repositório de usuários.
"""

import pytest

from app.core.exceptions import NotFound
from app.modules.users.repository import UserRepository
from app.modules.users.filters import PaginationFilters


async def test_get_by_id_success(db_session, user_factory):
    user = await user_factory()
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)

    repo = UserRepository(db_session)

    result = await repo.get_by_id(user.id)

    assert result.id == user.id
    assert result.email == user.email


@pytest.mark.asyncio
async def test_get_by_id_not_found(db_session):
    repo = UserRepository(db_session)

    with pytest.raises(NotFound):
        await repo.get_by_id(9999)


@pytest.mark.asyncio
async def test_get_by_email_success(db_session, user_factory):
    user = await user_factory(email="email@test.com")
    db_session.add(user)
    await db_session.commit()

    repo = UserRepository(db_session)

    result = await repo.get_by_email("email@test.com")

    assert result.email == "email@test.com"


@pytest.mark.asyncio
async def test_get_by_email_not_found(db_session):
    repo = UserRepository(db_session)

    with pytest.raises(NotFound):
        await repo.get_by_email("notfound@test.com")


@pytest.mark.asyncio
async def test_get_by_phone_success(db_session, user_factory):
    user = await user_factory(phone="5511999999999")
    db_session.add(user)
    await db_session.commit()

    repo = UserRepository(db_session)

    result = await repo.get_by_phone("5511999999999")

    assert result.phone == "5511999999999"


@pytest.mark.asyncio
async def test_fetch_page_returns_paginated_users(db_session, user_factory):
    users = [await user_factory(email=f"user{i}@test.com") for i in range(5)]
    db_session.add_all(users)
    await db_session.commit()

    repo = UserRepository(db_session)

    result = await repo.fetch_page(page=1, page_size=2)

    assert len(result) == 2


@pytest.mark.asyncio
async def test_fetch_page_with_filters(db_session, user_factory):
    active_user = await user_factory(email="active@test.com", is_active=True)
    inactive_user = await user_factory(email="inactive@test.com", is_active=False)

    assert active_user.is_active
    assert not inactive_user.is_active

    db_session.add_all([active_user, inactive_user])
    await db_session.commit()

    repo = UserRepository(db_session)

    filters = PaginationFilters(is_active=True)
    result = await repo.fetch_page(page=1, page_size=10, filters=filters)

    assert len(result) == 2
    assert result[1].email == "active@test.com"


@pytest.mark.asyncio
async def test_count_users(db_session, user_factory):
    users = [
        await user_factory(is_active=True),
        await user_factory(is_active=False),
        await user_factory(is_active=True),
    ]
    db_session.add_all(users)
    await db_session.commit()

    repo = UserRepository(db_session)

    assert await repo.count() == 4


@pytest.mark.asyncio
async def test_count_with_filters(db_session, user_factory):
    db_session.add_all(
        [
            await user_factory(is_active=True),
            await user_factory(is_active=False),
        ]
    )
    await db_session.commit()

    repo = UserRepository(db_session)

    filters = PaginationFilters(is_active=True)
    count = await repo.count(filters=filters)

    assert count == 2


@pytest.mark.asyncio
async def test_update_user(db_session, user_factory):
    user = await user_factory(email="old@test.com")
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)

    user.email = "new@test.com"

    repo = UserRepository(db_session)
    await repo.update(user)

    refreshed = await repo.get_by_id(user.id)
    assert refreshed.email == "new@test.com"


@pytest.mark.asyncio
async def test_delete_user(db_session, user_factory):
    user = await user_factory()
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)

    repo = UserRepository(db_session)
    await repo.delete(user)

    with pytest.raises(NotFound):
        await repo.get_by_id(user.id)
