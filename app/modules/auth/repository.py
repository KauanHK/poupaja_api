from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.common.base_repository import BaseCreateRepository
from app.modules.users.model import User
from app.modules.users.schemas import UserCreate
from app.utils.hashing import hash_password
from app.core.exceptions import AlreadyExists, UniqueConstraintViolation


class AuthRepository(BaseCreateRepository[User]):

    def __init__(
        self,
        db: AsyncSession,
    ):

        super().__init__(db=db, model=User)

    async def create_from_schema(
        self,
        data: UserCreate,
    ) -> User:
        """
        Cria um novo usuário.

        Args:
            data: Dados do usuário.

        Returns:
            User: Usuário criado.

        Raises:
            ValidationError: Se dados inválidos.
            AlreadyExists: Se usuário já existe.
        """

        user = User(
            name=data.name,
            phone=data.phone,
            email=data.email,
            doc_type=data.doc_type,
            doc_number=data.doc_number,
            password_hash=await hash_password(data.password),
            expiration=data.expiration,
            is_admin=data.is_admin,
            is_premium=data.is_premium,
        )

        try:
            return await super().create(user)
        except UniqueConstraintViolation as exc:
            raise AlreadyExists("Usuário com dado email ou telefone já existe") from exc
