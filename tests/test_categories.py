"""Testes para as rotas de categorias."""

import pytest
from unittest.mock import AsyncMock, patch
from fastapi.testclient import TestClient

from app.main import app
from app.models.categories import TransactionCategory
from app.models.transaction_type import TransactionType
from app.models.user import User
from app.core.exceptions import NotFound, CategoryAlreadyExists
from app.core.config import settings


# ============================================================================
# Fixtures
# ============================================================================

@pytest.fixture
def client():
    """Cliente de teste do FastAPI."""
    return TestClient(app)


@pytest.fixture
def mock_service():
    """Mock do CategoryService."""
    return AsyncMock()


@pytest.fixture
def mock_user():
    """Mock de usuário autenticado."""
    return User(
        id=1,
        name="Test User",
        email="test@example.com",
        is_admin=False,
    )


@pytest.fixture
def mock_admin():
    """Mock de usuário admin."""
    return User(
        id=1,
        name="Admin User",
        email="admin@example.com",
        is_admin=True,
    )


@pytest.fixture
def sample_category():
    """Categoria de exemplo."""
    return TransactionCategory(
        id=1,
        name="Alimentação",
        type=TransactionType.EXPENSE,
        color="#FF5733",
    )


def test_admin(client: TestClient):

    response = client.post(
        '/auth/login',
        json={
            "username": settings.FIRST_ADMIN_EMAIL,
            "password": settings.FIRST_ADMIN_PASSWORD
        }
    )
    assert response.status_code == 200
    assert "access_token" in response.json()


# ============================================================================
# Testes POST / (Criar Categoria)
# ============================================================================

def test_create_category_success(client: TestClient):
    """Testa criação de categoria com sucesso."""

    response = client.post(
        "/categories",
        headers={
            'x-bot-secret': settings.BOT_API_SECRET
        },
        json={
            "name": "Alimentação",
            "type": "expense",
            "color": "#FF5733",
        }
    )
    
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Alimentação"
    assert data["type"] == "expense"
    assert data["color"] == "#FF5733"
    

def test_create_category_missing_fields(client, mock_admin):
    """Testa criação sem campos obrigatórios."""
    with patch('app.routers.categories.get_bot_or_current_admin_user', return_value=mock_admin):
        # Act - falta o campo 'type'
        response = client.post(
            "/categories",
            json={
                "name": "Test",
            }
        )
        
        # Assert
        assert response.status_code == 422  # Unprocessable Entity


def test_create_category_invalid_type(client, mock_admin):
    """Testa criação com tipo inválido."""
    with patch('app.routers.categories.get_bot_or_current_admin_user', return_value=mock_admin):
        # Act
        response = client.post(
            "/categories",
            json={
                "name": "Test",
                "type": "invalid_type",  # Deve ser 'income' ou 'expense'
            }
        )
        
        # Assert
        assert response.status_code == 422


def test_create_category_invalid_color(client, mock_admin):
    """Testa criação com cor inválida."""
    with patch('app.routers.categories.get_bot_or_current_admin_user', return_value=mock_admin):
        # Act
        response = client.post(
            "/categories",
            json={
                "name": "Test",
                "type": "expense",
                "color": "invalid",  # Deve ser #RRGGBB
            }
        )
        
        # Assert
        assert response.status_code == 422


def test_create_category_duplicate(client, mock_service, mock_admin):
    """Testa criação de categoria duplicada."""
    # Arrange
    mock_service.create.side_effect = CategoryAlreadyExists("Category already exists")
    
    with patch('app.routers.categories.get_bot_or_current_admin_user', return_value=mock_admin), \
         patch('app.routers.categories.get_category_service', return_value=mock_service):
        
        # Act
        response = client.post(
            "/categories",
            json={
                "name": "Duplicada",
                "type": "expense",
            }
        )
        
        # Assert
        assert response.status_code == 409  # Conflict


def test_create_category_requires_admin(client, mock_user):
    """Testa que criação requer usuário admin."""
    # Arrange - simula usuário não-admin
    with patch('app.routers.categories.get_bot_or_current_admin_user') as mock_auth:
        mock_auth.side_effect = Exception("Forbidden")
        
        # Act
        response = client.post(
            "/categories",
            json={
                "name": "Test",
                "type": "expense",
            }
        )
        
        # Assert
        assert response.status_code in [401, 403]  # Unauthorized ou Forbidden


# ============================================================================
# Testes GET / (Listar Categorias Paginadas)
# ============================================================================

def test_list_categories_success(client, mock_service, mock_user, sample_category):
    """Testa listagem de categorias com sucesso."""
    # Arrange
    mock_service.get_categories_paginated.return_value = {
        "items": [sample_category],
        "total": 1,
        "page": 1,
        "page_size": 20,
        "total_pages": 1,
    }
    
    with patch('app.routers.categories.get_bot_or_logged_user', return_value=mock_user), \
         patch('app.routers.categories.get_category_service', return_value=mock_service):
        
        # Act
        response = client.get("/categories")
        
        # Assert
        assert response.status_code == 200
        data = response.json()
        assert "items" in data
        assert "total" in data
        assert "page" in data
        assert data["total"] == 1
        assert len(data["items"]) == 1


def test_list_categories_empty(client, mock_service, mock_user):
    """Testa listagem quando não há categorias."""
    # Arrange
    mock_service.get_categories_paginated.return_value = {
        "items": [],
        "total": 0,
        "page": 1,
        "page_size": 20,
        "total_pages": 0,
    }
    
    with patch('app.routers.categories.get_bot_or_logged_user', return_value=mock_user), \
         patch('app.routers.categories.get_category_service', return_value=mock_service):
        
        # Act
        response = client.get("/categories")
        
        # Assert
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 0
        assert len(data["items"]) == 0


def test_list_categories_with_filters(client, mock_service, mock_user):
    """Testa listagem com filtros."""
    # Arrange
    mock_service.get_categories_paginated.return_value = {
        "items": [],
        "total": 0,
        "page": 1,
        "page_size": 20,
        "total_pages": 0,
    }
    
    with patch('app.routers.categories.get_bot_or_logged_user', return_value=mock_user), \
         patch('app.routers.categories.get_category_service', return_value=mock_service):
        
        # Act
        response = client.get("/categories?type=income&page=1&page_size=10")
        
        # Assert
        assert response.status_code == 200
        
        # Verifica que service foi chamado
        mock_service.get_categories_paginated.assert_called_once()
        call_args = mock_service.get_categories_paginated.call_args
        filters = call_args.kwargs["filters"]
        assert filters.type == TransactionType.INCOME


def test_list_categories_requires_auth(client):
    """Testa que listagem requer autenticação."""
    # Arrange - simula sem autenticação
    with patch('app.routers.categories.get_bot_or_logged_user') as mock_auth:
        mock_auth.side_effect = Exception("Unauthorized")
        
        # Act
        response = client.get("/categories")
        
        # Assert
        assert response.status_code in [401, 403]


# ============================================================================
# Testes GET /{cat_id} (Obter Categoria)
# ============================================================================

def test_get_category_success(client, mock_service, mock_user, sample_category):
    """Testa obter categoria por ID com sucesso."""
    # Arrange
    mock_service.get_by_id.return_value = sample_category
    
    with patch('app.routers.categories.get_bot_or_logged_user', return_value=mock_user), \
         patch('app.routers.categories.get_category_service', return_value=mock_service):
        
        # Act
        response = client.get("/categories/1")
        
        # Assert
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == 1
        assert data["name"] == "Alimentação"
        
        # Verifica que service foi chamado com ID correto
        mock_service.get_by_id.assert_called_once_with(category_id=1)


def test_get_category_not_found(client, mock_service, mock_user):
    """Testa obter categoria inexistente."""
    # Arrange
    mock_service.get_by_id.side_effect = NotFound("Category not found")
    
    with patch('app.routers.categories.get_bot_or_logged_user', return_value=mock_user), \
         patch('app.routers.categories.get_category_service', return_value=mock_service):
        
        # Act
        response = client.get("/categories/999")
        
        # Assert
        assert response.status_code == 404


def test_get_category_invalid_id(client, mock_user):
    """Testa obter categoria com ID inválido."""
    with patch('app.routers.categories.get_bot_or_logged_user', return_value=mock_user):
        # Act
        response = client.get("/categories/invalid")
        
        # Assert
        assert response.status_code == 422  # Tipo inválido


def test_get_category_requires_auth(client):
    """Testa que obter categoria requer autenticação."""
    # Arrange
    with patch('app.routers.categories.get_bot_or_logged_user') as mock_auth:
        mock_auth.side_effect = Exception("Unauthorized")
        
        # Act
        response = client.get("/categories/1")
        
        # Assert
        assert response.status_code in [401, 403]


# ============================================================================
# Testes DELETE /{cat_id} (Deletar Categoria)
# ============================================================================

def test_delete_category_success(client, mock_service, mock_admin):
    """Testa deleção de categoria com sucesso."""
    # Arrange
    mock_service.delete.return_value = None
    
    with patch('app.routers.categories.get_bot_or_current_admin_user', return_value=mock_admin), \
         patch('app.routers.categories.get_category_service', return_value=mock_service):
        
        # Act
        response = client.delete("/categories/1")
        
        # Assert
        assert response.status_code == 200
        
        # Verifica que service foi chamado
        mock_service.delete.assert_called_once_with(category_id=1)


def test_delete_category_not_found(client, mock_service, mock_admin):
    """Testa deleção de categoria inexistente."""
    # Arrange
    mock_service.delete.side_effect = NotFound("Category not found")
    
    with patch('app.routers.categories.get_bot_or_current_admin_user', return_value=mock_admin), \
         patch('app.routers.categories.get_category_service', return_value=mock_service):
        
        # Act
        response = client.delete("/categories/999")
        
        # Assert
        assert response.status_code == 404


def test_delete_category_requires_admin(client, mock_user):
    """Testa que deleção requer usuário admin."""
    # Arrange
    with patch('app.routers.categories.get_bot_or_current_admin_user') as mock_auth:
        mock_auth.side_effect = Exception("Forbidden")
        
        # Act
        response = client.delete("/categories/1")
        
        # Assert
        assert response.status_code in [401, 403]


def test_delete_category_invalid_id(client, mock_admin):
    """Testa deleção com ID inválido."""
    with patch('app.routers.categories.get_bot_or_current_admin_user', return_value=mock_admin):
        # Act
        response = client.delete("/categories/invalid")
        
        # Assert
        assert response.status_code == 422


# ============================================================================
# Testes de Integração (Sequência de Operações)
# ============================================================================

def test_create_list_get_delete_sequence(client, mock_service, mock_admin, mock_user, sample_category):
    """Testa sequência completa de operações."""
    # Arrange
    mock_service.create.return_value = sample_category
    mock_service.get_categories_paginated.return_value = {
        "items": [sample_category],
        "total": 1,
        "page": 1,
        "page_size": 20,
        "total_pages": 1,
    }
    mock_service.get_by_id.return_value = sample_category
    mock_service.delete.return_value = None
    
    with patch('app.routers.categories.get_bot_or_current_admin_user', return_value=mock_admin), \
         patch('app.routers.categories.get_bot_or_logged_user', return_value=mock_user), \
         patch('app.routers.categories.get_category_service', return_value=mock_service):
        
        # 1. Criar categoria
        create_response = client.post(
            "/categories",
            json={"name": "Test", "type": "expense"}
        )
        assert create_response.status_code == 201
        category_id = create_response.json()["id"]
        
        # 2. Listar categorias
        list_response = client.get("/categories")
        assert list_response.status_code == 200
        assert len(list_response.json()["items"]) == 1
        
        # 3. Obter categoria específica
        get_response = client.get(f"/categories/{category_id}")
        assert get_response.status_code == 200
        
        # 4. Deletar categoria
        delete_response = client.delete(f"/categories/{category_id}")
        assert delete_response.status_code == 200


# ============================================================================
# Testes Parametrizados
# ============================================================================

@pytest.mark.parametrize("category_type,expected_valid", [
    ("income", True),
    ("expense", True),
    ("invalid", False),
    ("", False),
])
def test_create_category_type_validation(client, mock_service, mock_admin, category_type, expected_valid):
    """Testa validação de tipo com múltiplos valores."""
    # Arrange
    mock_service.create.return_value = TransactionCategory(
        id=1, name="Test", type=TransactionType.EXPENSE
    )
    
    with patch('app.routers.categories.get_bot_or_current_admin_user', return_value=mock_admin), \
         patch('app.routers.categories.get_category_service', return_value=mock_service):
        
        # Act
        response = client.post(
            "/categories",
            json={
                "name": "Test",
                "type": category_type,
            }
        )
        
        # Assert
        if expected_valid:
            assert response.status_code == 201
        else:
            assert response.status_code == 422


@pytest.mark.parametrize("color,expected_valid", [
    ("#FF5733", True),
    ("#000000", True),
    ("#FFFFFF", True),
    ("FF5733", False),    # Sem #
    ("#FFF", False),      # Muito curto
    ("invalid", False),   # Inválido
    (None, True),         # Opcional
])
def test_create_category_color_validation(client, mock_service, mock_admin, color, expected_valid):
    """Testa validação de cor com múltiplos valores."""
    # Arrange
    mock_service.create.return_value = TransactionCategory(
        id=1, name="Test", type=TransactionType.EXPENSE, color=color
    )
    
    with patch('app.routers.categories.get_bot_or_current_admin_user', return_value=mock_admin), \
         patch('app.routers.categories.get_category_service', return_value=mock_service):
        
        # Act
        payload = {"name": "Test", "type": "expense"}
        if color is not None:
            payload["color"] = color
        
        response = client.post("/categories", json=payload)
        
        # Assert
        if expected_valid:
            assert response.status_code == 201
        else:
            assert response.status_code == 422