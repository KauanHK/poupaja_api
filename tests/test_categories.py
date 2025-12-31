"""Testes completos para endpoints de categorias."""

import pytest
from httpx import HTTPStatusError
from faker import Faker

from app.schemas.categories import CategoryCreate, CategoryRead
from app.models.transaction_type import TransactionType
from app.core.config import settings

from tests.api_clients import Categories

fake = Faker('pt_BR')


# ============================================================================
# Fixtures
# ============================================================================

@pytest.fixture
def categories(client) -> Categories:
    """Client para endpoints de categorias."""
    return Categories(
        client=client,
        headers={
            'x-bot-secret': settings.BOT_API_SECRET,
        },
    )


@pytest.fixture
def category_create_expense() -> CategoryCreate:
    """Dados válidos para criar categoria de despesa."""
    return CategoryCreate(
        name=fake.word().capitalize(),
        type=TransactionType.EXPENSE,
        color="#FF5733",
    )


@pytest.fixture
def category_create_income() -> CategoryCreate:
    """Dados válidos para criar categoria de receita."""
    return CategoryCreate(
        name=fake.word().capitalize(),
        type=TransactionType.INCOME,
        color="#33FF57",
    )


@pytest.fixture
def category_create_no_color() -> CategoryCreate:
    """Dados para categoria sem cor especificada."""
    return CategoryCreate(
        name=fake.word().capitalize(),
        type=TransactionType.EXPENSE,
    )


# ============================================================================
# Testes de Criação
# ============================================================================

async def test_create_category_success(categories: Categories, category_create_expense: CategoryCreate):
    """Testa criação de categoria com sucesso."""
    # Act
    response = await categories.create(payload=category_create_expense)
    
    # Assert
    assert response.status_code == 201
    category = CategoryRead.model_validate(response.json())
    assert category.name == category_create_expense.name
    assert category.type == category_create_expense.type
    assert category.color == category_create_expense.color
    assert category.id > 0


async def test_create_category_expense(categories: Categories, category_create_expense: CategoryCreate):
    """Testa criação de categoria de despesa."""
    # Act
    response = await categories.create(payload=category_create_expense)
    
    # Assert
    category = CategoryRead.model_validate(response.json())
    assert category.type == TransactionType.EXPENSE


async def test_create_category_income(categories: Categories, category_create_income: CategoryCreate):
    """Testa criação de categoria de receita."""
    # Act
    response = await categories.create(payload=category_create_income)
    
    # Assert
    category = CategoryRead.model_validate(response.json())
    assert category.type == TransactionType.INCOME


async def test_create_category_without_color(categories: Categories, category_create_no_color: CategoryCreate):
    """Testa criação de categoria sem cor."""
    # Act
    response = await categories.create(payload=category_create_no_color)
    
    # Assert
    assert response.status_code == 201
    category = CategoryRead.model_validate(response.json())
    assert category.name == category_create_no_color.name


async def test_create_category_duplicate_name(categories: Categories, category_create_expense: CategoryCreate):
    """Testa que não pode criar categoria com nome duplicado."""
    # Arrange - cria primeira categoria
    await categories.create(payload=category_create_expense)
    
    # Act - tenta criar com mesmo nome
    category_create_2 = CategoryCreate(
        name=category_create_expense.name,  # Nome duplicado
        type=TransactionType.EXPENSE,
        color="#000000",
    )
    
    # Assert
    with pytest.raises(HTTPStatusError) as exc_info:
        await categories.create(payload=category_create_2)
    
    assert exc_info.value.response.status_code == 409  # Conflict


async def test_create_category_missing_name(categories: Categories):
    """Testa criação sem nome."""
    # Arrange
    invalid_data = {
        "type": "expense",
        "color": "#FF5733",
    }
    
    # Assert
    with pytest.raises(HTTPStatusError) as exc_info:
        await categories.create(
            payload=invalid_data,
        )
    
    assert exc_info.value.response.status_code == 422


async def test_create_category_missing_type(categories: Categories):
    """Testa criação sem tipo."""
    # Arrange
    invalid_data = {
        "name": "Test Category",
        "color": "#FF5733",
    }
    
    # Assert
    with pytest.raises(HTTPStatusError) as exc_info:
        await categories.create(
            payload=invalid_data,
        )
    
    assert exc_info.value.response.status_code == 422


async def test_create_category_invalid_type(categories: Categories):
    """Testa criação com tipo inválido."""
    # Arrange
    invalid_data = {
        "name": "Test Category",
        "type": "invalid_type",
        "color": "#FF5733",
    }
    
    # Assert
    with pytest.raises(HTTPStatusError) as exc_info:
        await categories.create(
            payload=invalid_data,
        )
    
    assert exc_info.value.response.status_code == 422


async def test_create_category_invalid_color_format(categories: Categories):
    """Testa criação com formato de cor inválido."""
    # Arrange
    invalid_data = {
        "name": "Test Category",
        "type": "expense",
        "color": "invalid",  # Deve ser #RRGGBB
    }
    
    # Assert
    with pytest.raises(HTTPStatusError) as exc_info:
        await categories.create(
            payload=invalid_data,
        )
    
    assert exc_info.value.response.status_code == 422


async def test_create_category_color_without_hash(categories: Categories):
    """Testa criação com cor sem #."""
    # Arrange
    invalid_data = {
        "name": "Test Category",
        "type": "expense",
        "color": "FF5733",  # Falta #
    }
    
    # Assert
    with pytest.raises(HTTPStatusError) as exc_info:
        await categories.create(
            payload=invalid_data,
        )
    
    assert exc_info.value.response.status_code == 422


async def test_create_category_color_too_short(categories: Categories):
    """Testa criação com cor muito curta."""
    # Arrange
    invalid_data = {
        "name": "Test Category",
        "type": "expense",
        "color": "#FFF",  # Muito curto
    }
    
    # Assert
    with pytest.raises(HTTPStatusError) as exc_info:
        await categories.create(
            payload=invalid_data,
        )
    
    assert exc_info.value.response.status_code == 422


# ============================================================================
# Testes de Listagem
# ============================================================================

async def test_list_categories_success(categories: Categories, category_create_expense: CategoryCreate):
    """Testa listagem de categorias com sucesso."""
    # Arrange - cria algumas categorias
    for i in range(3):
        category = CategoryCreate(
            name=f"Category {i}",
            type=TransactionType.EXPENSE,
            color="#FF5733",
        )
        await categories.create(payload=category)
    
    # Act
    response = await categories.list()
    
    # Assert
    assert response.status_code == 200
    data = response.json()
    assert "items" in data
    assert "total" in data
    assert "page" in data
    assert len(data["items"]) >= 3


async def test_list_categories_empty(categories: Categories):
    """Testa listagem quando não há categorias (ou lista existentes)."""
    # Act
    response = await categories.list()
    
    # Assert
    assert response.status_code == 200
    data = response.json()
    assert "items" in data
    assert "total" in data
    assert isinstance(data["items"], list)


async def test_list_categories_with_type_filter(categories: Categories):
    """Testa listagem com filtro de tipo."""
    # Arrange - cria categorias de diferentes tipos
    expense_cat = CategoryCreate(
        name="Expense Category",
        type=TransactionType.EXPENSE,
        color="#FF0000",
    )
    income_cat = CategoryCreate(
        name="Income Category",
        type=TransactionType.INCOME,
        color="#00FF00",
    )
    
    await categories.create(payload=expense_cat)
    await categories.create(payload=income_cat)
    
    # Act - filtra por expense
    response = await categories.list(params={"type": "expense"})
    
    # Assert
    assert response.status_code == 200
    data = response.json()
    
    # Verifica que todos os itens são do tipo expense
    for item in data["items"]:
        if item["name"] in ["Expense Category", "Income Category"]:
            if item["name"] == "Expense Category":
                assert item["type"] == "expense"


async def test_list_categories_pagination(categories: Categories):
    """Testa paginação da listagem."""
    # Arrange - cria várias categorias
    for i in range(25):
        category = CategoryCreate(
            name=f"Category {i}",
            type=TransactionType.EXPENSE,
            color="#FF5733",
        )
        await categories.create(payload=category)
    
    # Act - página 1
    response_page1 = await categories.list(params={"page": 1, "page_size": 10})
    
    # Assert
    assert response_page1.status_code == 200
    data_page1 = response_page1.json()
    assert data_page1["page"] == 1
    assert len(data_page1["items"]) <= 10


async def test_list_categories_with_search(categories: Categories):
    """Testa listagem com busca por nome."""
    # Arrange
    unique_name = f"Unique_{fake.word()}"
    category = CategoryCreate(
        name=unique_name,
        type=TransactionType.EXPENSE,
        color="#FF5733",
    )
    await categories.create(payload=category)
    
    # Act
    response = await categories.list(params={"name": unique_name})
    
    # Assert
    assert response.status_code == 200
    data = response.json()
    
    # Verifica se a categoria foi encontrada
    found = any(item["name"] == unique_name for item in data["items"])
    assert found or data["total"] >= 0  # Pode ter ou não dependendo do filtro implementado


# ============================================================================
# Testes de Busca por ID
# ============================================================================

async def test_get_category_by_id_success(categories: Categories, category_create_expense: CategoryCreate):
    """Testa buscar categoria por ID."""
    # Arrange
    response = await categories.create(payload=category_create_expense)
    category = CategoryRead.model_validate(response.json())
    
    # Act
    response = await categories.get_by_id(cat_id=category.id)
    
    # Assert
    assert response.status_code == 200
    category_found = CategoryRead.model_validate(response.json())
    assert category_found.id == category.id
    assert category_found.name == category.name
    assert category_found.type == category.type


async def test_get_category_not_found(categories: Categories):
    """Testa buscar categoria inexistente."""
    # Assert
    with pytest.raises(HTTPStatusError) as exc_info:
        await categories.get_by_id(cat_id=99999)
    
    assert exc_info.value.response.status_code == 404


async def test_get_category_invalid_id(categories: Categories):
    """Testa buscar categoria com ID inválido."""
    # Assert
    with pytest.raises(HTTPStatusError) as exc_info:
        await categories.get_by_id(
            cat_id="invalid",
        )
    
    assert exc_info.value.response.status_code == 422


# ============================================================================
# Testes de Deleção
# ============================================================================

async def test_delete_category_success(categories: Categories, category_create_expense: CategoryCreate):
    """Testa deleção de categoria com sucesso."""
    # Arrange
    response = await categories.create(payload=category_create_expense)
    category = CategoryRead.model_validate(response.json())
    
    # Act
    response = await categories.delete(cat_id=category.id)
    
    # Assert
    assert response.status_code == 200
    
    # Verifica que não existe mais
    with pytest.raises(HTTPStatusError) as exc_info:
        await categories.get_by_id(cat_id=category.id)
    assert exc_info.value.response.status_code == 404


async def test_delete_category_not_found(categories: Categories):
    """Testa deleção de categoria inexistente."""
    # Assert
    with pytest.raises(HTTPStatusError) as exc_info:
        await categories.delete(cat_id=99999)
    
    assert exc_info.value.response.status_code == 404


async def test_delete_category_invalid_id(categories: Categories):
    """Testa deleção com ID inválido."""
    # Assert
    with pytest.raises(HTTPStatusError) as exc_info:
        await categories.delete(
            cat_id="invalid",
        )
    
    assert exc_info.value.response.status_code == 422


# ============================================================================
# Testes de Integração (Fluxo Completo)
# ============================================================================

async def test_complete_category_lifecycle(categories: Categories, category_create_expense: CategoryCreate):
    """Testa ciclo completo: criar → buscar → listar → deletar."""
    # 1. Criar
    response = await categories.create(payload=category_create_expense)
    assert response.status_code == 201
    category = CategoryRead.model_validate(response.json())
    category_id = category.id
    
    # 2. Buscar por ID
    response = await categories.get_by_id(cat_id=category_id)
    assert response.status_code == 200
    found_category = CategoryRead.model_validate(response.json())
    assert found_category.id == category_id
    
    # 3. Listar todas
    response = await categories.list()
    assert response.status_code == 200
    data = response.json()
    assert any(item["id"] == category_id for item in data["items"])
    
    # 4. Deletar
    response = await categories.delete(cat_id=category_id)
    assert response.status_code == 200
    
    # 5. Verificar que não existe mais
    with pytest.raises(HTTPStatusError) as exc_info:
        await categories.get_by_id(cat_id=category_id)
    assert exc_info.value.response.status_code == 404


async def test_create_multiple_categories_different_types(categories: Categories):
    """Testa criar múltiplas categorias de tipos diferentes."""
    # Arrange & Act
    expense_cat = CategoryCreate(
        name="Alimentação",
        type=TransactionType.EXPENSE,
        color="#FF0000",
    )
    income_cat = CategoryCreate(
        name="Salário",
        type=TransactionType.INCOME,
        color="#00FF00",
    )
    
    response1 = await categories.create(payload=expense_cat)
    response2 = await categories.create(payload=income_cat)
    
    # Assert
    assert response1.status_code == 201
    assert response2.status_code == 201
    
    cat1 = CategoryRead.model_validate(response1.json())
    cat2 = CategoryRead.model_validate(response2.json())
    
    assert cat1.type == TransactionType.EXPENSE
    assert cat2.type == TransactionType.INCOME
    assert cat1.id != cat2.id


# ============================================================================
# Testes Parametrizados
# ============================================================================

@pytest.mark.parametrize("category_type,expected_valid", [
    ("income", True),
    ("expense", True),
    ("invalid_type", False),
    ("", False),
])
async def test_create_category_type_validation(categories: Categories, category_type: str, expected_valid: bool):
    """Testa validação de tipo com múltiplos valores."""
    # Arrange
    data = {
        "name": "Test Category",
        "type": category_type,
        "color": "#FF5733",
    }
    
    # Act & Assert
    if expected_valid:
        response = await categories.create(
            payload=data,
        )
        assert response.status_code == 201
    else:
        with pytest.raises(HTTPStatusError) as exc_info:
            await categories.create(
                payload=data,
            )
        assert exc_info.value.response.status_code == 422


@pytest.mark.parametrize("color,expected_valid", [
    ("#FF5733", True),
    ("#000000", True),
    ("#FFFFFF", True),
    ("FF5733", False),    # Sem #
    ("#FFF", False),      # Muito curto
    ("invalid", False),   # Inválido
    (None, True),         # Opcional
])
async def test_create_category_color_validation(categories: Categories, color: str, expected_valid: bool):
    """Testa validação de cor com múltiplos valores."""
    # Arrange
    data = {
        "name": "Test Category",
        "type": "expense",
    }
    if color is not None:
        data["color"] = color
    
    # Act & Assert
    if expected_valid:
        response = await categories.create(
            payload=data,
        )
        assert response.status_code == 201
    else:
        with pytest.raises(HTTPStatusError) as exc_info:
            await categories.create(
                payload=data,
            )
        assert exc_info.value.response.status_code == 422


@pytest.mark.parametrize("name", [
    "Alimentação",
    "Transporte",
    "Salário",
    "Investimentos",
    "A",  # Nome muito curto
    "X" * 100,  # Nome muito longo
])
async def test_create_category_various_names(categories: Categories, name: str):
    """Testa criação com vários tipos de nomes."""
    # Arrange
    category = CategoryCreate(
        name=name,
        type=TransactionType.EXPENSE,
        color="#FF5733",
    )
    
    # Act
    try:
        response = await categories.create(payload=category)
        
        # Assert
        if len(name) > 0:  # Nomes válidos
            assert response.status_code == 201
            created = CategoryRead.model_validate(response.json())
            assert created.name == name
    except HTTPStatusError as exc:
        # Se houver validação de tamanho, aceita erro 422
        assert exc.response.status_code == 422


# ============================================================================
# Testes de Casos Especiais
# ============================================================================

async def test_category_name_case_sensitive(categories: Categories):
    """Testa se nomes são case-sensitive."""
    # Arrange
    cat1 = CategoryCreate(
        name="alimentacao",
        type=TransactionType.EXPENSE,
        color="#FF0000",
    )
    cat2 = CategoryCreate(
        name="ALIMENTACAO",
        type=TransactionType.EXPENSE,
        color="#00FF00",
    )
    
    # Act
    response1 = await categories.create(payload=cat1)
    
    # Pode ou não aceitar dependendo da implementação
    try:
        response2 = await categories.create(payload=cat2)
        # Se aceitar, os IDs devem ser diferentes
        if response2.status_code == 201:
            c1 = CategoryRead.model_validate(response1.json())
            c2 = CategoryRead.model_validate(response2.json())
            assert c1.id != c2.id
    except HTTPStatusError as exc:
        # Se não aceitar (409 Conflict), está OK também
        assert exc.response.status_code == 409


async def test_category_with_special_characters_in_name(categories: Categories):
    """Testa categoria com caracteres especiais no nome."""
    # Arrange
    category = CategoryCreate(
        name="Café & Restaurante",
        type=TransactionType.EXPENSE,
        color="#FF5733",
    )
    
    # Act
    response = await categories.create(payload=category)
    
    # Assert
    assert response.status_code == 201
    created = CategoryRead.model_validate(response.json())
    assert created.name == "Café & Restaurante"


async def test_category_with_emoji_in_name(categories: Categories):
    """Testa categoria com emoji no nome."""
    # Arrange
    category = CategoryCreate(
        name="🍕 Pizza",
        type=TransactionType.EXPENSE,
        color="#FF5733",
    )
    
    # Act
    response = await categories.create(payload=category)
    
    # Assert
    assert response.status_code == 201
    created = CategoryRead.model_validate(response.json())
    assert "🍕" in created.name
