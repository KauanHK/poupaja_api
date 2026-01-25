"""
Repositório para operações de autenticação.
"""

from app.common.session_manager import SessionManager
from app.core.exceptions import AlreadyExists, UniqueConstraintViolation
from app.modules.users.model import User


class AuthRepository(SessionManager[User]):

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
            self.add(user)
            await self.flush()
            await self.refresh(user)
            return user
        except UniqueConstraintViolation as exc:
            raise AlreadyExists("Usuário com dado email ou telefone já existe") from exc
