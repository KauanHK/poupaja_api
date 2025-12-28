from fastapi import Response

from app.schemas.user import UserRead, UserRead
from app.schemas.auth import LoginIn, Token

from tests.api_clients import BaseAPIClient
from tests.api_clients.endpoints import Auth as AuthEndpoints


class Auth(BaseAPIClient):

    async def register(
        self,
        *,
        payload: UserRead,
        headers: dict | None = None,
    ) -> Response:
        """Helper para criar um usuário via auth."""
        
        return await self.client.post(
            AuthEndpoints.REGISTER,
            headers=headers,
            json=payload.model_dump(mode='json'),
        )
    
    async def register_validate(
        self,
        *,
        payload: UserRead,
        headers: dict | None = None,
    ) -> UserRead:
        """Cria um usuário e valida."""
        
        response = await self.register(
            payload=payload,
            headers=headers,
        )
        return self.validate(response, UserRead)

    async def login(
        self,
        *,
        login_in: LoginIn,
        headers: dict | None = None,
    ) -> Response:
        """Helper para login via bot."""
        
        return await self.client.post(
            AuthEndpoints.LOGIN,
            headers=headers,
            json=login_in.model_dump(mode='json'),
        )
    
    async def login_validate(
        self,
        *,
        login_in: LoginIn,
        headers: dict | None = None,
    ) -> Response:
        """Helper para login via bot e validação da resposta."""
        
        response = await self.login(
            login_in=login_in,
            headers=headers,
        )
        return self.validate(response, Token)
