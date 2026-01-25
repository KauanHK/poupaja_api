"""
Conftest para o UserRepository.
"""

from datetime import datetime, timedelta, timezone

from faker import Faker
import pytest

from app.modules.users.model import User
from app.modules.users.repository import UserRepository
from app.utils.hashing import hash_password


@pytest.fixture
def user_repository(db_session):
    return UserRepository(session=db_session)


@pytest.fixture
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
