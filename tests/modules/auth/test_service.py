"""
Testes para o serviço de autenticação.
"""

from datetime import timezone
from faker import Faker
import pytest
from unittest.mock import AsyncMock, Mock

from app.core.exceptions import (
    InvalidCredentials,
    PermissionDenied,
    NotFound,
)
from app.modules.auth.service import AuthService
from app.modules.auth.schemas import LoginIn
from app.modules.users.model import User
from app.modules.users.schemas import UserCreate


@pytest.fixture(scope="module")
def faker():
    return Faker("pt_BR")


@pytest.fixture
def uow():
    uow = AsyncMock()
    uow.__aenter__.return_value = uow
    uow.__aexit__.return_value = None
    return uow


@pytest.fixture
def auth_repository():
    return AsyncMock()


@pytest.fixture
def user_repository():
    return AsyncMock()


@pytest.fixture
def plan_service():
    plan = Mock()
    plan.calculate_expiration.return_value = None
    plan.is_premium.return_value = True
    return plan


@pytest.fixture
def auth_service(uow, auth_repository, user_repository, plan_service):
    return AuthService(
        uow=uow,
        auth_repository=auth_repository,
        user_repository=user_repository,
        plan_service=plan_service,
    )


@pytest.mark.asyncio
async def test_register_success(auth_service, auth_repository, faker: Faker):
    auth_repository.register.return_value = User(id=1)

    data = UserCreate(
        username=faker.user_name(),
        email=faker.email(),
        phone=faker.phone_number(),
        password=faker.password(),
        doc_type="cpf",
        doc_number=faker.cpf(),
        is_active=True,
        plan="Poupa Já -  Assistente Financeiro -  Anual - Premium",
    )

    user = await auth_service.register(data)

    auth_repository.register.assert_called_once()
    assert user.id == 1


@pytest.mark.asyncio
async def test_authenticate_success(
    auth_service, user_repository, faker: Faker, monkeypatch
):

    user = User(
        id=123,
        email=faker.email(),
        password_hash="hashed",
        is_active=True,
        is_premium=True,
        expiration=faker.future_datetime(tzinfo=timezone.utc),
    )

    user_repository.find.return_value = user

    monkeypatch.setattr(
        "app.modules.auth.service.verify_password",
        AsyncMock(return_value=True),
    )

    login = LoginIn(username=user.email, password="123456")

    result = await auth_service.authenticate(login)

    assert result == user


@pytest.mark.asyncio
async def test_authenticate_user_not_found(auth_service, user_repository):
    user_repository.find.side_effect = NotFound("")

    login = LoginIn(username="x@test.com", password="123456")

    with pytest.raises(InvalidCredentials):
        await auth_service.authenticate(login)


@pytest.mark.asyncio
async def test_authenticate_user_inactive(auth_service, user_repository):
    user_repository.find.return_value = User(
        is_active=False,
        is_premium=True,
        password_hash="x",
    )

    login = LoginIn(username="test@test.com", password="123456")

    with pytest.raises(PermissionDenied):
        await auth_service.authenticate(login)


@pytest.mark.asyncio
async def test_authenticate_user_not_premium(
    auth_service, user_repository, faker: Faker
):
    user_repository.find.return_value = User(
        is_active=True,
        is_premium=False,
        password_hash="x",
        expiration=faker.future_datetime(tzinfo=timezone.utc),
    )

    login = LoginIn(username="test@test.com", password="123456")

    with pytest.raises(PermissionDenied):
        await auth_service.authenticate(login)


@pytest.mark.asyncio
async def test_authenticate_invalid_password(
    auth_service, user_repository, monkeypatch, faker
):
    user_repository.find.return_value = User(
        is_active=True,
        is_premium=True,
        password_hash="hashed",
        expiration=faker.future_datetime(tzinfo=timezone.utc),
    )

    monkeypatch.setattr(
        "app.modules.auth.service.verify_password",
        AsyncMock(return_value=False),
    )

    login = LoginIn(username="test@test.com", password="wrong_password")

    with pytest.raises(InvalidCredentials):
        await auth_service.authenticate(login)


@pytest.mark.asyncio
async def test_login_success(auth_service, monkeypatch):
    user = User(id=1)

    monkeypatch.setattr(
        auth_service,
        "authenticate",
        AsyncMock(return_value=user),
    )

    fake_token = "header.payload.signature"
    monkeypatch.setattr(
        "app.modules.auth.service.create_access_token",
        Mock(return_value=fake_token),
    )

    login = LoginIn(username="test@test.com", password="123456")

    result = await auth_service.login(login)

    assert result.access_token == fake_token
    assert result.user_id == 1
    assert result.token_type == "bearer"
