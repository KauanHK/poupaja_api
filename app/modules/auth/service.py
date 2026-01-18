from app.modules.users.schemas import UserCreate
from app.modules.users.model import User
from app.modules.auth.repository import AuthRepository
from app.modules.users.service import UserService
from app.core.exceptions import (
    InvalidCredentials,
    PermissionDenied,
    NotFound,
)
from app.core.security import create_access_token
from app.utils.hashing import verify_password


class AuthService:

    def __init__(
        self,
        auth_repository: AuthRepository,
        user_service: UserService,
    ) -> None:

        self.repo = auth_repository
        self.user_service = user_service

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

        return await self.repo.create_from_schema(data=data)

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

        print(1)
        user = await self.authenticate(email=username, password=password)
        print(2)
        token = create_access_token(subject=user.id)
        return {"access_token": token, "token_type": "bearer", "user_id": user.id}

    def _default_password(self, user: User) -> str:
        return user.phone
