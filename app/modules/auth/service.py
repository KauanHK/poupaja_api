"""
Serviço de autenticação.
"""

from app.common.uow import UnitOfWork
from app.core.exceptions import (
    InvalidCredentials,
    PermissionDenied,
    NotFound,
)
from app.core.security import create_access_token
from app.modules.auth.repository import AuthRepository
from app.modules.plans.service import PlanService
from app.modules.users.model import User
from app.modules.users.schemas import UserCreate
from app.modules.users.service import UserService
from app.utils.hashing import hash_password, verify_password


class AuthService:

    def __init__(
        self,
        uow: UnitOfWork,
        auth_repository: AuthRepository,
        user_service: UserService,
        plan_service: PlanService,
    ) -> None:

        self.uow = uow
        self.repo = auth_repository
        self.user_service = user_service
        self.plan_service = plan_service

    async def register(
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

        expiration = self.plan_service.calculate_expiration(data.plan)
        is_premium = self.plan_service.is_premium(data.plan)

        user = User(
            username=data.username,
            phone=data.phone,
            email=data.email,
            doc_type=data.doc_type,
            doc_number=data.doc_number,
            password_hash=hash_password(data.password),
            is_admin=data.is_admin,
            is_active=data.is_active,
            is_premium=is_premium,
            expiration=expiration,
        )
        async with self.uow:
            return await self.repo.register(user=user)

    async def authenticate(
        self,
        email: str,
        password: str,
    ) -> User:
        """
        Autentica um usuário.

        Args:
            db (AsyncSession): Sessão do banco de dados.
            username (str): Nome de usuário (email ou telefone).
            password (str): Senha do usuário.
        """

        try:
            user = await self.user_service.find(email=email)
        except NotFound as exc:
            raise InvalidCredentials("User not found") from exc

        if not user.is_premium_active:
            raise PermissionDenied(
                "Acesso negado. Usuário não é premium ou está inativo."
            )

        if not await verify_password(password, user.password_hash):
            raise InvalidCredentials("Invalid email or password")

        return user

    async def login(self, username: str, password: str) -> dict:
        """
        Realiza o login de um usuário.

        Args:
            db (AsyncSession): Sessão do banco de dados.
            username (str): Nome de usuário (atualmente, aceita apenas email).
            password (str): Senha do usuário.
        """

        user = await self.authenticate(email=username, password=password)
        token = create_access_token(subject=user.id)
        return {"access_token": token, "token_type": "bearer", "user_id": user.id}
