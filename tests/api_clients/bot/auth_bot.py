from fastapi import status
from httpx import Response
from faker import Faker
from datetime import date

from app.schemas.user import (
    UserCreate,
    UserRead,
    UserUpdate,
    UserSearchParams,
)

from tests.api_clients.endpoints import BotEndpoints
from .bot import BaseBot, bot_headers

fake = Faker("pt_BR")


class AuthBot(BaseBot):

    async def register_random_user(
        self,
        is_premium: bool = False,
    ) -> UserRead:
        
        user_create = UserCreate(
            name=fake.name(),
            phone=fake.phone_number(),
            email=fake.email(),
            password=fake.password(length=10),
            expiration=date.today().isoformat(),
            is_premium=is_premium,
        )

        response = await self.register(
            payload=user_create,
        )

        assert response.status_code == status.HTTP_201_CREATED, response.text

        user_data = response.json()
        user = UserRead.model_validate(user_data)

        assert user.phone == user_create.phone
        assert user.email == user_create.email
        assert user.name == user_create.name
        assert user.is_premium == user_create.is_premium

        return user

    @bot_headers
    async def register(
        self,
        *,
        payload: UserCreate,
        headers: dict | None = None,
    ) -> Response:
        """Helper para criar um usuário via bot."""
        
        return await self.client.post(
            BotEndpoints.AUTH_REGISTER,
            headers=headers,
            json=payload.model_dump(mode='json'),
        )
    
    @bot_headers
    async def register_validate(
        self,
        *,
        payload: UserCreate,
        headers: dict | None = None,
    ) -> UserRead:
        """Cria um usuário e valida."""
        
        response = await self.register(
            payload=payload,
            headers=headers,
        )
        return self.validate(response, UserRead)

    @bot_headers
    async def list(
        self,
        *,
        params: dict | None = None,
        headers: dict | None = None,
    ) -> Response:
        """Helper para listar usuários via bot."""
        
        return await self.client.get(
            BotEndpoints.BOT_USERS,
            headers=headers,
            params=params,
        )
    
    @bot_headers
    async def list_validate(
        self,
        *,
        params: dict | None = None,
        headers: dict | None = None,
    ) -> list[UserCreate]:
        """Lista usuários e valida."""
        
        response = await self.list(
            params=params,
            headers=headers,
        )
        return self.validate_list(response, UserRead)
    
    @bot_headers
    async def find(
        self,
        *,
        params: UserSearchParams,
        headers: dict | None = None,
    ) -> Response:
        """Helper para buscar um usuário via bot."""
        
        return await self.client.get(
            f'{BotEndpoints.BOT_USERS_FIND}',
            headers=headers,
            params=params.model_dump(mode='json', exclude_unset=True),
        )
    
    @bot_headers
    async def find_validate(
        self,
        *,
        params: UserSearchParams,
        headers: dict | None = None,
    ) -> UserRead:
        """Busca um usuário e valida."""
        
        response = await self.find(
            params=params,
            headers=headers,
        )
        return self.validate(response, UserRead)

    @bot_headers
    async def get(
        self,
        *,
        user_id: int,
        headers: dict | None = None,
    ) -> Response:
        """Helper para obter um usuário via bot."""
        
        return await self.client.get(
            f'{BotEndpoints.BOT_USERS}{user_id}',
            headers=headers,
        )
    
    @bot_headers
    async def get_v(
        self,
        *,
        user_id: int,
        headers: dict | None = None,
    ) -> UserRead:
        """Obtém um usuário e valida."""
        
        response = await self.get(
            user_id=user_id,
            headers=headers,
        )
        return self.validate(response, UserRead)
    
    @bot_headers
    async def update(
        self,
        *,
        user_id: int,
        payload: UserUpdate,
        headers: dict | None = None,
    ) -> Response:
        """Helper para atualizar um usuário via bot."""
        
        return await self.client.put(
            f'{BotEndpoints.BOT_USERS}{user_id}',
            headers=headers,
            json=payload.model_dump(mode='json'),
        )
    
    @bot_headers
    async def update_validate(
        self,
        *,
        user_id: int,
        payload: UserUpdate,
        headers: dict | None = None,
    ) -> UserRead:
        """Atualiza um usuário e valida."""
        
        response = await self.update(
            user_id=user_id,
            payload=payload,
            headers=headers,
        )
        return self.validate(response, UserRead)
    
    @bot_headers
    async def delete(
        self,
        *,
        user_id: int,
        headers: dict | None = None,
    ) -> Response:
        """Helper para deletar um usuário via bot."""
        
        return await self.client.delete(
            f'{BotEndpoints.BOT_USERS}{user_id}',
            headers=headers,
        )
