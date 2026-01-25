"""
Repositório para operações de autenticação.
"""

from sqlalchemy.ext.asyncio import AsyncSession

from app.common.session_manager import SessionManager
from app.core.exceptions import AlreadyExists, UniqueConstraintViolation
from app.modules.users.model import User


class AuthRepository:

    def __init__(self, session: AsyncSession) -> None:
        self.sessions_manager = SessionManager[User](session=session)

    async def register(
        self,
        user: User,
    ) -> User:
        """
        Cria um novo usuário.

        Args:
            user: Usuário a ser criado.

        Returns:
            User: Usuário criado.

        Raises:
            AlreadyExists: Se usuário já existe.
        """

        try:
            self.sessions_manager.add(user)
            await self.sessions_manager.flush()
            await self.sessions_manager.refresh(user)
            return user
        except UniqueConstraintViolation as exc:
            raise AlreadyExists(
                "Usuário com este email ou telefone já existe"
            ) from exc
