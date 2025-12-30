import pytest
from faker import Faker
from datetime import date, timedelta

from app.schemas.user import UserCreate
from app.schemas.auth import LoginIn
from app.core.config import settings

# from tests.api_clients import Auth
# from tests.api_clients.bot.auth_bot import AuthBot

# fake = Faker("pt_BR")


# @pytest.mark.asyncio
# async def test_admin_user_creation(auth: Auth):
#     return
    
#     response = await auth.login(
#         json={
#             'username': settings.FIRST_ADMIN_EMAIL,
#             'password': settings.FIRST_ADMIN_PASSWORD,
#         }
#     )
#     assert response.status_code == 200, response.text
#     token = response.json().get("access_token")
#     assert token


# @pytest.mark.asyncio
# async def test_user_registration(
#     auth: Auth,
#     auth_bot: AuthBot,
#     is_premium: bool = False
# ):
#     # Desabilitado
#     return
    
#     user_create = UserCreate(
#         name=fake.name(),
#         phone=fake.phone_number(),
#         email=fake.email(),
#         password=fake.password(length=10),
#         expiration=(date.today() + timedelta(days=365)).isoformat(),
#         is_premium=is_premium,
#     )

#     user_read = await auth.register_validate(payload=user_create)
#     assert user_read.email == user_create.email
#     assert user_read.is_active is True
#     assert user_read.is_premium is False
#     assert user_read.phone == user_create.phone

#     assert await auth_bot.get_v(
#         user_id=user_read.id,
#     ) == user_read


# @pytest.mark.parametrize('is_premium', [True, False])
# @pytest.mark.asyncio
# async def test_login(auth: Auth, auth_bot: AuthBot, is_premium: bool):

#     user_create = UserCreate(
#         name=fake.name(),
#         phone=fake.phone_number(),
#         email=fake.email(),
#         password=fake.password(length=10),
#         expiration=(date.today() + timedelta(days=365)).isoformat(),
#         is_premium=is_premium,
#     )

#     await auth_bot.register(payload=user_create)

#     login_in = LoginIn(
#         username=user_create.email,
#         password=user_create.password,
#     )

#     response = await auth.login(
#         login_in=login_in,
#     )

#     if not is_premium:
#         assert response.status_code == 403, response.text
#         return
    
#     assert response.status_code == 200, response.text
#     token = response.json().get("access_token")
#     assert token
