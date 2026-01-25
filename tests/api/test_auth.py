import pytest
from httpx import HTTPStatusError
from faker import Faker

from app.modules.users.schemas import UserCreate, UserRead
from app.modules.auth.schemas import LoginIn
from app.core.config import settings

from tests.api_clients import Auth

fake = Faker("pt_BR")


async def test_admin_user_creation(auth: Auth):
    """
    Verificar se o usuário admin inicial foi criado.
    O teste não o cria, apenas verifica sua existência,
    pois ele deve ser criado automaticamente na inicialização da aplicação.
    """

    response = await auth.login(
        payload=LoginIn(
            username=settings.FIRST_ADMIN_EMAIL,
            password=settings.FIRST_ADMIN_PASSWORD,
        )
    )
    token = response.json().get("access_token")
    assert token


async def test_user_registration(
    auth: Auth,
    user_create: UserCreate,
):

    response = await auth.register(payload=user_create)
    assert response.status_code == 201, response.text

    user_read = UserRead.model_validate(response.json())

    assert user_read.username == user_create.username
    assert user_read.phone == user_create.phone
    assert user_read.email == user_create.email
    assert not user_read.is_active
    assert user_read.is_premium == user_create.is_premium
    assert user_read.expiration == user_create.expiration
    assert user_read.is_admin == user_create.is_admin


async def test_registration_without_bot_secret(
    auth: Auth,
    user_create: UserCreate,
):

    with pytest.raises(HTTPStatusError) as exc_info:
        await auth.register(
            payload=user_create,
            headers={},
        )

    assert exc_info.value.response.status_code == 401


async def test_login(
    auth: Auth,
    users,
    user_create: UserCreate,
):

    user_create.is_premium = True
    register_response = await auth.register(payload=user_create)
    user = register_response.json()

    # Ativa o usuário
    await users.activate(user_id=user["id"])

    response = await auth.login(
        payload=LoginIn(
            username=user_create.email,
            password=user_create.password,
        ),
    )

    assert response.status_code == 200, response.text
    token = response.json().get("access_token")
    assert token


async def test_login_non_premium_user(
    auth: Auth,
    users,
    user_create: UserCreate,
):

    user_create.is_premium = False
    register_response = await auth.register(payload=user_create)
    user = register_response.json()

    # Ativa o usuário
    await users.activate(user_id=user["id"])

    with pytest.raises(HTTPStatusError) as exc_info:
        await auth.login(
            payload=LoginIn(
                username=user_create.email,
                password=user_create.password,
            ),
        )

    assert exc_info.value.response.status_code == 403
