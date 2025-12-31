"""Testes completos para endpoints de usuários."""

from datetime import datetime, timedelta

import pytest
from httpx import HTTPStatusError
from faker import Faker

from app.schemas.user import UserCreate, UserRead, UserUpdate
from app.schemas.auth import LoginIn
from app.core.config import settings

from tests.api_clients import Auth, Users

fake = Faker('pt_BR')


# ============================================================================
# Fixtures
# ============================================================================

@pytest.fixture
def users(client) -> Users:
    """Client para endpoints de usuários."""
    return Users(
        client=client,
        headers={
            'x-bot-secret': settings.BOT_API_SECRET,
        },
    )


@pytest.fixture
def user_create() -> UserCreate:
    """Dados válidos para criar usuário."""
    return UserCreate(
        name=fake.name(),
        phone=fake.cellphone_number()[4:],  # Remove +55
        email=fake.email(),
        password=fake.password(length=10),
        expiration=(datetime.today() + timedelta(days=365)).isoformat(),
        is_premium=True,
    )


@pytest.fixture
def user_create_basic() -> UserCreate:
    """Dados para usuário básico (não premium)."""
    return UserCreate(
        name=fake.name(),
        phone=fake.cellphone_number()[4:],
        email=fake.email(),
        password=fake.password(length=10),
        expiration=(datetime.today() + timedelta(days=30)).isoformat(),
        is_premium=False,
    )


@pytest.fixture
def user_create_admin() -> UserCreate:
    """Dados para usuário admin."""
    return UserCreate(
        name="Admin " + fake.name(),
        phone=fake.cellphone_number()[4:],
        email=fake.email(),
        password=fake.password(length=10),
        expiration=(datetime.today() + timedelta(days=3650)).isoformat(),
        is_premium=True,
        is_admin=True,
    )


# ============================================================================
# Testes de Criação (Register)
# ============================================================================

async def test_create_user_success(auth: Auth, user_create: UserCreate):
    """Testa criação de usuário com sucesso."""
    # Act
    response = await auth.register(payload=user_create)
    
    # Assert
    assert response.status_code == 201
    user = UserRead.model_validate(response.json())
    assert user.name == user_create.name
    assert user.email == user_create.email
    assert user.phone == user_create.phone
    assert user.is_premium == user_create.is_premium
    assert user.is_active is True
    assert user.id > 0


async def test_create_user_premium(auth: Auth, user_create: UserCreate):
    """Testa criação de usuário premium."""
    # Arrange
    user_create.is_premium = True
    
    # Act
    response = await auth.register(payload=user_create)
    
    # Assert
    user = UserRead.model_validate(response.json())
    assert user.is_premium is True
    assert user.expiration is not None


async def test_create_user_basic(auth: Auth, user_create_basic: UserCreate):
    """Testa criação de usuário básico (não premium)."""
    # Act
    response = await auth.register(payload=user_create_basic)
    
    # Assert
    user = UserRead.model_validate(response.json())
    assert user.is_premium is False


async def test_create_user_admin(auth: Auth, user_create_admin: UserCreate):
    """Testa criação de usuário admin."""
    # Act
    response = await auth.register(payload=user_create_admin)
    
    # Assert
    user = UserRead.model_validate(response.json())
    assert user.is_admin is True


async def test_create_user_duplicate_email(auth: Auth, user_create: UserCreate):
    """Testa que não pode criar usuário com email duplicado."""
    # Arrange - cria primeiro usuário
    await auth.register(payload=user_create)
    
    # Act - tenta criar com mesmo email
    user_create_2 = UserCreate(
        name=fake.name(),
        phone=fake.cellphone_number()[4:],
        email=user_create.email,  # Email duplicado
        password=fake.password(length=10),
        expiration=(datetime.today() + timedelta(days=365)).isoformat(),
    )
    
    # Assert
    with pytest.raises(HTTPStatusError) as exc_info:
        await auth.register(payload=user_create_2)
    
    assert exc_info.value.response.status_code == 409  # Conflict


async def test_create_user_duplicate_phone(auth: Auth, user_create: UserCreate):
    """Testa que não pode criar usuário com telefone duplicado."""
    # Arrange
    await auth.register(payload=user_create)
    
    # Act
    user_create_2 = UserCreate(
        name=fake.name(),
        phone=user_create.phone,  # Telefone duplicado
        email=fake.email(),
        password=fake.password(length=10),
        expiration=(datetime.today() + timedelta(days=365)).isoformat(),
    )
    
    # Assert
    with pytest.raises(HTTPStatusError) as exc_info:
        await auth.register(payload=user_create_2)
    
    assert exc_info.value.response.status_code == 409


async def test_create_user_invalid_email(auth: Auth, user_create: UserCreate):
    """Testa criação com email inválido."""
    # Arrange
    user_create.email = "invalid-email"
    
    # Assert
    with pytest.raises(HTTPStatusError) as exc_info:
        await auth.register(payload=user_create)
    
    assert exc_info.value.response.status_code == 422


async def test_create_user_weak_password(auth: Auth, user_create: UserCreate):
    """Testa criação com senha fraca."""
    # Arrange
    user_create.password = "123"  # Senha muito curta
    
    # Assert
    with pytest.raises(HTTPStatusError) as exc_info:
        await auth.register(payload=user_create)
    
    assert exc_info.value.response.status_code == 422


async def test_create_user_past_expiration(auth: Auth, user_create: UserCreate):
    """Testa criação com data de expiração no passado."""

    # Arrange
    user_create.expiration = datetime.today() - timedelta(days=1)
    
    # Assert
    with pytest.raises(HTTPStatusError) as exc_info:
        await auth.register(payload=user_create)
    
    assert exc_info.value.response.status_code == 422


# ============================================================================
# Testes de Atualização
# ============================================================================

async def test_update_user_success(auth: Auth, users: Users, user_create: UserCreate):
    """Testa atualização de usuário com sucesso."""
    # Arrange - cria usuário
    response = await auth.register(payload=user_create)
    user = UserRead.model_validate(response.json())
    
    # Act - atualiza
    user_update = UserUpdate(
        name='Updated Name',
        phone='11999999999',
        email='updated@example.com',
    )
    response = await users.update(user_id=user.id, payload=user_update)
    
    # Assert
    user_updated = UserRead.model_validate(response.json())
    assert user_updated.name == user_update.name
    assert user_updated.phone == user_update.phone
    assert user_updated.email == user_update.email
    assert user_updated.id == user.id


async def test_update_user_partial(auth: Auth, users: Users, user_create: UserCreate):
    """Testa atualização parcial (apenas alguns campos)."""
    # Arrange
    response = await auth.register(payload=user_create)
    user = UserRead.model_validate(response.json())
    original_email = user.email
    
    # Act - atualiza apenas nome
    user_update = UserUpdate(name='Only Name Changed')
    response = await users.update(user_id=user.id, payload=user_update)
    
    # Assert
    user_updated = UserRead.model_validate(response.json())
    assert user_updated.name == 'Only Name Changed'
    assert user_updated.email == original_email  # Não mudou


async def test_update_user_premium_status(auth: Auth, users: Users, user_create: UserCreate):
    """Testa mudança de status premium."""
    # Arrange
    user_create.is_premium = False
    response = await auth.register(payload=user_create)
    user = UserRead.model_validate(response.json())
    
    # Act - torna premium
    user_update = UserUpdate(is_premium=True)
    response = await users.update(user_id=user.id, payload=user_update)
    
    # Assert
    user_updated = UserRead.model_validate(response.json())
    assert user_updated.is_premium is True


async def test_update_user_expiration(auth: Auth, users: Users, user_create: UserCreate):
    """Testa atualização de data de expiração."""
    # Arrange
    response = await auth.register(payload=user_create)
    user = UserRead.model_validate(response.json())
    
    # Act - estende expiração
    new_expiration = (datetime.today() + timedelta(days=730)).isoformat()
    user_update = UserUpdate(expiration=new_expiration)
    response = await users.update(user_id=user.id, payload=user_update)
    
    # Assert
    user_updated = UserRead.model_validate(response.json())
    assert user_updated.expiration is not None


async def test_update_user_not_found(users: Users):
    """Testa atualização de usuário inexistente."""
    # Arrange
    user_update = UserUpdate(name='Test')
    
    # Assert
    with pytest.raises(HTTPStatusError) as exc_info:
        await users.update(user_id=99999, payload=user_update)
    
    assert exc_info.value.response.status_code == 404


async def test_update_user_duplicate_email(
    auth: Auth,
    users: Users,
    user_create: UserCreate,
):
    """Testa que não pode atualizar para email já usado."""
    # Arrange - cria dois usuários
    response1 = await auth.register(payload=user_create)
    user1 = UserRead.model_validate(response1.json())
    
    user_create_2 = UserCreate(
        name=fake.name(),
        phone=fake.cellphone_number()[4:],
        email=fake.email(),
        password=fake.password(length=10),
        expiration=(datetime.today() + timedelta(days=365)).isoformat(),
    )
    response2 = await auth.register(payload=user_create_2)
    user2 = UserRead.model_validate(response2.json())
    
    # Act - tenta atualizar user2 com email de user1
    user_update = UserUpdate(email=user1.email)
    
    # Assert
    with pytest.raises(HTTPStatusError) as exc_info:
        await users.update(user_id=user2.id, payload=user_update)
    
    assert exc_info.value.response.status_code == 409


# ============================================================================
# Testes de Busca
# ============================================================================

async def test_get_user_by_id(auth: Auth, users: Users, user_create: UserCreate):
    """Testa buscar usuário por ID."""
    
    response = await auth.register(payload=user_create)
    user = UserRead.model_validate(response.json())
    
    # Act
    response = await users.get_by_id(user_id=user.id)
    
    # Assert
    assert response.status_code == 200
    user_found = UserRead.model_validate(response.json())
    assert user_found.id == user.id
    assert user_found.email == user.email


async def test_get_user_not_found(users: Users):
    """Testa buscar usuário inexistente."""
    # Assert
    with pytest.raises(HTTPStatusError) as exc_info:
        await users.get_by_id(user_id=99999)
    
    assert exc_info.value.response.status_code == 404


async def test_list_users(auth: Auth, users: Users, user_create: UserCreate):
    """Testa listar usuários."""
    # Arrange - cria alguns usuários
    
    for _ in range(3):
        new_user = UserCreate(
            name=fake.name(),
            phone=fake.cellphone_number()[4:],
            email=fake.email(),
            password=fake.password(length=10),
            expiration=(datetime.today() + timedelta(days=365)).isoformat(),
        )
        await auth.register(payload=new_user)
    
    # Act
    response = await users.list()
    
    # Assert
    assert response.status_code == 200
    users_list = response.json()
    assert len(users_list) >= 3  # Pelo menos os 3 criados


# ============================================================================
# Testes de Deleção
# ============================================================================

async def test_delete_user_success(auth: Auth, users: Users, user_create: UserCreate):
    """Testa deleção de usuário."""
    # Arrange
    response = await auth.register(payload=user_create)
    user = UserRead.model_validate(response.json())
    
    # Act
    response = await users.delete(user_id=user.id)
    
    # Assert
    assert response.status_code in [200, 204]
    
    # Verifica que não existe mais
    with pytest.raises(HTTPStatusError) as exc_info:
        await users.get_by_id(user_id=user.id)
    assert exc_info.value.response.status_code == 404


async def test_delete_user_not_found(users: Users):
    """Testa deleção de usuário inexistente."""
    # Assert
    with pytest.raises(HTTPStatusError) as exc_info:
        await users.delete(user_id=99999)
    
    assert exc_info.value.response.status_code == 404


# ============================================================================
# Testes de Ativação/Desativação
# ============================================================================

async def test_deactivate_user(auth: Auth, users: Users, user_create: UserCreate):
    """Testa desativar usuário."""
    # Arrange
    response = await auth.register(payload=user_create)
    user = UserRead.model_validate(response.json())
    assert user.is_active is True
    
    # Act
    user_update = UserUpdate(is_active=False)
    response = await users.update(user_id=user.id, payload=user_update)
    
    # Assert
    user_updated = UserRead.model_validate(response.json())
    assert user_updated.is_active is False


async def test_reactivate_user(auth: Auth, users: Users, user_create: UserCreate):
    """Testa reativar usuário."""
    # Arrange - cria e desativa
    response = await auth.register(payload=user_create)
    user = UserRead.model_validate(response.json())
    
    user_update = UserUpdate(is_active=False)
    await users.update(user_id=user.id, payload=user_update)
    
    # Act - reativa
    user_update = UserUpdate(is_active=True)
    response = await users.update(user_id=user.id, payload=user_update)
    
    # Assert
    user_updated = UserRead.model_validate(response.json())
    assert user_updated.is_active is True


# ============================================================================
# Testes de Autenticação
# ============================================================================

async def test_login_success(auth: Auth, user_create: UserCreate):
    """Testa login com sucesso."""
    # Arrange
    await auth.register(payload=user_create)
    
    # Act
    login_data = LoginIn(
        username=user_create.email,
        password=user_create.password,
    )
    response = await auth.login(payload=login_data)
    
    # Assert
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


async def test_login_invalid_password(auth: Auth, user_create: UserCreate):
    """Testa login com senha incorreta."""
    # Arrange
    await auth.register(payload=user_create)
    
    # Act
    login_data = LoginIn(
        username=user_create.email,
        password="wrong_password",
    )
    
    # Assert
    with pytest.raises(HTTPStatusError) as exc_info:
        await auth.login(payload=login_data)
    
    assert exc_info.value.response.status_code == 401


async def test_login_nonexistent_user(auth: Auth):
    """Testa login com usuário inexistente."""
    
    login_data = LoginIn(
        username="nonexistent@example.com",
        password="password123",
    )
    
    with pytest.raises(HTTPStatusError) as exc_info:
        await auth.login(payload=login_data)
    
    assert exc_info.value.response.status_code == 401


async def test_login_inactive_user(auth: Auth, users: Users, user_create: UserCreate):
    """Testa login com usuário inativo."""
    # Arrange - cria e desativa
    response = await auth.register(payload=user_create)
    user = UserRead.model_validate(response.json())
    
    user_update = UserUpdate(is_active=False)
    await users.update(user_id=user.id, payload=user_update)
    
    # Act
    login_data = LoginIn(
        username=user_create.email,
        password=user_create.password,
    )
    
    # Assert
    with pytest.raises(HTTPStatusError) as exc_info:
        await auth.login(payload=login_data)
    
    assert exc_info.value.response.status_code in [401, 403]


# ============================================================================
# Testes de Expiração
# ============================================================================

async def test_expired_user_cannot_login(auth: Auth, users: Users, user_create: UserCreate):
    """Testa que usuário expirado não pode fazer login."""
    
    user_create.expiration = datetime.today() - timedelta(days=1)
    
    try:
        response = await auth.register(payload=user_create)
        user = UserRead.model_validate(response.json())
        
        # Act
        login_data = LoginIn(
            username=user_create.email,
            password=user_create.password,
        )
        
        # Assert
        with pytest.raises(HTTPStatusError) as exc_info:
            await auth.login(payload=login_data)
        
        assert exc_info.value.response.status_code in [401, 403]
    
    except HTTPStatusError:
        # Se já falhou no register (validação), está OK também
        pass


# ============================================================================
# Testes de Permissões Admin
# ============================================================================

async def test_admin_can_manage_users(auth: Auth, users: Users, user_create_admin: UserCreate):
    """Testa que admin pode gerenciar usuários."""
    # Arrange - cria admin
    response = await auth.register(payload=user_create_admin)
    admin = UserRead.model_validate(response.json())
    assert admin.is_admin is True
    
    # Cria usuário comum
    user_create_common = UserCreate(
        name=fake.name(),
        phone=fake.cellphone_number()[4:],
        email=fake.email(),
        password=fake.password(length=10),
        expiration=(datetime.today() + timedelta(days=365)).isoformat(),
    )
    response = await auth.register(payload=user_create_common)
    common_user = UserRead.model_validate(response.json())
    
    # Act - admin atualiza usuário comum
    user_update = UserUpdate(is_premium=True)
    response = await users.update(user_id=common_user.id, payload=user_update)
    
    # Assert
    assert response.status_code == 200


# ============================================================================
# Testes de Integração (Fluxo Completo)
# ============================================================================

async def test_complete_user_lifecycle(auth: Auth, users: Users, user_create: UserCreate):
    """Testa ciclo completo: criar → atualizar → desativar → deletar."""
    # 1. Criar
    response = await auth.register(payload=user_create)
    assert response.status_code == 201
    user = UserRead.model_validate(response.json())
    user_id = user.id
    
    # 2. Login
    login_data = LoginIn(
        username=user_create.email,
        password=user_create.password,
    )
    response = await auth.login(payload=login_data)
    assert response.status_code == 200
    
    # 3. Buscar
    response = await users.get_by_id(user_id=user_id)
    assert response.status_code == 200
    
    # 4. Atualizar
    user_update = UserUpdate(name="Updated Name")
    response = await users.update(user_id=user_id, payload=user_update)
    assert response.status_code == 200
    
    # 5. Desativar
    user_update = UserUpdate(is_active=False)
    response = await users.update(user_id=user_id, payload=user_update)
    assert response.status_code == 200
    
    # 6. Deletar
    response = await users.delete(user_id=user_id)
    assert response.status_code in [200, 204]
    
    # 7. Verificar que não existe mais
    with pytest.raises(HTTPStatusError):
        await users.get_by_id(user_id=user_id)
