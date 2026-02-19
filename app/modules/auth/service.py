"""
Serviço de autenticação.
"""

from datetime import datetime, timezone
import logging

from app.db.uow import UnitOfWork
from app.core.exceptions import (
    AppException,
    InvalidCredentials,
    PermissionDenied,
    NotFound,
)
from app.core.security import create_access_token
from app.modules.auth.repository import AuthRepository
from app.modules.auth.schemas import LoginIn, Token
from app.modules.plans.service import PlanService
from app.modules.users.filters import UserFind
from app.modules.users.model import User
from app.modules.users.schemas import UserCreate
from app.modules.users.repository import UserRepository
from app.utils.hashing import hash_password, verify_password

logger = logging.getLogger(__name__)


class AuthService:

    def __init__(
        self,
        uow: UnitOfWork,
        auth_repository: AuthRepository,
        user_repository: UserRepository,
        plan_service: PlanService,
    ) -> None:

        self.uow = uow
        self.repo = auth_repository
        self.user_repo = user_repository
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
            name=data.name,
            phone=data.phone,
            email=data.email,
            doc_type=data.doc_type,
            doc_number=data.doc_number,
            password_hash=await hash_password(data.password),
            is_admin=data.is_admin,
            is_active=data.is_active,
            is_premium=is_premium,
            expiration=expiration,
        )

        logger.info("Registrando o usuário: %s, %s", user.email, user.phone)
        async with self.uow:
            user = await self.repo.register(user=user)
        logger.info("Usuário registrado com sucesso: id=%s", user.id)
        return user

    async def authenticate(
        self,
        login_in: LoginIn,
    ) -> User:
        """
        Autentica um usuário.

        Args:
            db (AsyncSession): Sessão do banco de dados.
            username (str): Nome de usuário (email ou telefone).
            password (str): Senha do usuário.
        """

        try:
            user = await self.user_repo.find(filters=UserFind(email=login_in.username))
        except NotFound as exc:
            raise InvalidCredentials("User not found") from exc

        if not user.is_active:
            raise PermissionDenied("Usuário inativo.")
        if user.expiration < datetime.now(timezone.utc):
            raise PermissionDenied("Plano expirado.")
        if not user.is_premium:
            raise PermissionDenied("Usuário sem plano ativo.")

        if not await verify_password(login_in.password, user.password_hash):
            raise InvalidCredentials("Invalid email or password")

        return user

    async def login(
        self,
        login_in: LoginIn,
    ) -> Token:
        """
        Realiza o login de um usuário.

        Args:
            db (AsyncSession): Sessão do banco de dados.
            username (str): Nome de usuário (atualmente, aceita apenas email).
            password (str): Senha do usuário.
        """

        try:
            user = await self.authenticate(login_in=login_in)
        except AppException as exc:
            logger.info(
                "Falha na autenticação do usuário %s: %s",
                login_in.username, exc
            )
            raise

        user.last_login = datetime.now(timezone.utc)
        async with self.uow:
            await self.user_repo.update(user)
        
        logger.info("Usuário autenticado com sucesso (id=%s)", user.id)
        token = create_access_token(subject=user.id)
        return Token(access_token=token, token_type="bearer", user_id=user.id)
