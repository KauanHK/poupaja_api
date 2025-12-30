"""Testes para categorias de transação."""

import pytest
from unittest.mock import AsyncMock, MagicMock
from decimal import Decimal

from app.services.categories import CategoryService
from app.repositories.category import CategoryRepository
from app.schemas.categories import CategoryCreate, QueryCategories
from app.models.categories import TransactionCategory
from app.models.transaction_type import TransactionType
from app.core.exceptions import (
    NotFound,
    ValidationError,
    CategoryAlreadyExists,
)


@pytest.fixture
def mock_category_repo():
    """Mock do CategoryRepository."""
    return AsyncMock(spec=CategoryRepository)


@pytest.fixture
def category_service(mock_category_repo):
    """Instância do CategoryService com repository mockado."""
    return CategoryService(mock_category_repo)


@pytest.fixture
def sample_category():
    """Categoria de exemplo."""
    return TransactionCategory(
        id=1,
        name="Alimentação",
        type=TransactionType.EXPENSE,
        color="#FF5733",
    )


@pytest.fixture
def sample_category_create():
    """Schema para criar categoria."""
    return CategoryCreate(
        name="Salário",
        type=TransactionType.INCOME,
        color="#00FF00",
    )


@pytest.mark.asyncio
async def test_get_all_categories_success(category_service, mock_category_repo, sample_category):
    """Testa listagem de categorias com sucesso."""
    # Arrange
    mock_category_repo.get_list.return_value = [sample_category]
    
    # Act
    result = await category_service.get_categories_paginated()
    
    # Assert
    assert len(result) == 1
    assert result[0].name == "Alimentação"
    mock_category_repo.get_list.assert_called_once()


@pytest.mark.asyncio
async def test_get_all_categories_with_filters(category_service, mock_category_repo):
    """Testa listagem com filtros."""
    # Arrange
    filters = QueryCategories(type=TransactionType.INCOME)
    mock_category_repo.get_list.return_value = []
    
    # Act
    await category_service.get_all_categories(filters=filters, limit=10)
    
    # Assert
    mock_category_repo.get_list.assert_called_once_with(
        filters=filters,
        limit=10,
        offset=0,
    )


@pytest.mark.asyncio
async def test_get_all_categories_empty(category_service, mock_category_repo):
    """Testa quando não há categorias."""
    # Arrange
    mock_category_repo.get_list.return_value = []
    
    # Act
    result = await category_service.get_all_categories()
    
    # Assert
    assert len(result) == 0


@pytest.mark.asyncio
async def test_get_categories_paginated_success(category_service, mock_category_repo, sample_category):
    """Testa paginação de categorias."""
    # Arrange
    mock_category_repo.get_list.return_value = [sample_category]
    mock_category_repo.count.return_value = 1
    
    # Act
    result = await category_service.get_categories_paginated(page=1, page_size=20)
    
    # Assert
    assert result["total"] == 1
    assert result["page"] == 1
    assert result["page_size"] == 20
    assert result["total_pages"] == 1
    assert len(result["items"]) == 1


@pytest.mark.asyncio
async def test_get_categories_paginated_multiple_pages(category_service, mock_category_repo):
    """Testa paginação com múltiplas páginas."""
    # Arrange
    mock_category_repo.get_list.return_value = []
    mock_category_repo.count.return_value = 150
    
    # Act
    result = await category_service.get_categories_paginated(page=2, page_size=20)
    
    # Assert
    assert result["total"] == 150
    assert result["page"] == 2
    assert result["total_pages"] == 8  # 150 / 20 = 7.5 -> 8
    mock_category_repo.get_list.assert_called_once()


@pytest.mark.asyncio
async def test_get_categories_paginated_invalid_page(category_service, mock_category_repo):
    """Testa paginação com página inválida (corrige para 1)."""
    # Arrange
    mock_category_repo.get_list.return_value = []
    mock_category_repo.count.return_value = 0
    
    # Act
    result = await category_service.get_categories_paginated(page=-1, page_size=20)
    
    # Assert
    assert result["page"] == 1  # Corrigido automaticamente


# ============================================================================
# Testes do Service - get_category_by_id
# ============================================================================

@pytest.mark.asyncio
async def test_get_category_by_id_success(category_service, mock_category_repo, sample_category):
    """Testa busca de categoria por ID com sucesso."""
    # Arrange
    mock_category_repo.get_by_id.return_value = sample_category
    
    # Act
    result = await category_service.get_category_by_id(1)
    
    # Assert
    assert result.id == 1
    assert result.name == "Alimentação"
    mock_category_repo.get_by_id.assert_called_once_with(1)


@pytest.mark.asyncio
async def test_get_category_by_id_not_found(category_service, mock_category_repo):
    """Testa busca de categoria inexistente."""
    # Arrange
    mock_category_repo.get_by_id.side_effect = NotFound("Category not found")
    
    # Act & Assert
    with pytest.raises(NotFound):
        await category_service.get_category_by_id(999)


# ============================================================================
# Testes do Service - get_categories_by_type
# ============================================================================

@pytest.mark.asyncio
async def test_get_categories_by_type_income(category_service, mock_category_repo):
    """Testa busca de categorias por tipo (income)."""
    # Arrange
    income_category = TransactionCategory(
        id=1,
        name="Salário",
        type=TransactionType.INCOME,
        color="#00FF00",
    )
    mock_category_repo.get_by_type.return_value = [income_category]
    
    # Act
    result = await category_service.get_categories_by_type(TransactionType.INCOME)
    
    # Assert
    assert len(result) == 1
    assert result[0].type == TransactionType.INCOME
    mock_category_repo.get_by_type.assert_called_once_with("income")


@pytest.mark.asyncio
async def test_get_categories_by_type_expense(category_service, mock_category_repo):
    """Testa busca de categorias por tipo (expense)."""
    # Arrange
    mock_category_repo.get_by_type.return_value = []
    
    # Act
    result = await category_service.get_categories_by_type(TransactionType.EXPENSE)
    
    # Assert
    assert len(result) == 0
    mock_category_repo.get_by_type.assert_called_once_with("expense")


# ============================================================================
# Testes do Service - create_category
# ============================================================================

@pytest.mark.asyncio
async def test_create_category_success(
    category_service,
    mock_category_repo,
    sample_category_create,
    sample_category
):
    """Testa criação de categoria com sucesso."""
    # Arrange
    mock_category_repo.get_by_name.return_value = None  # Nome disponível
    mock_category_repo.create.return_value = sample_category
    
    # Act
    result = await category_service.create_category(sample_category_create)
    
    # Assert
    assert result.name == "Alimentação"
    mock_category_repo.get_by_name.assert_called_once()
    mock_category_repo.create.assert_called_once()


@pytest.mark.asyncio
async def test_create_category_empty_name(category_service, mock_category_repo):
    """Testa criação com nome vazio."""
    # Arrange
    data = CategoryCreate(name="  ", type=TransactionType.EXPENSE, color="#FF0000")
    
    # Act & Assert
    with pytest.raises(ValidationError, match="name cannot be empty"):
        await category_service.create_category(data)
    
    # Não deve chamar o repository
    mock_category_repo.create.assert_not_called()


@pytest.mark.asyncio
async def test_create_category_duplicate_name(
    category_service,
    mock_category_repo,
    sample_category_create,
    sample_category
):
    """Testa criação com nome duplicado."""
    # Arrange
    mock_category_repo.get_by_name.return_value = sample_category  # Nome já existe
    
    # Act & Assert
    with pytest.raises(CategoryAlreadyExists, match="already exists"):
        await category_service.create_category(sample_category_create)
    
    mock_category_repo.create.assert_not_called()


@pytest.mark.asyncio
async def test_create_category_invalid_type(category_service, mock_category_repo):
    """Testa criação com tipo inválido."""
    # Arrange
    data = CategoryCreate(name="Test", type="invalid_type", color="#FF0000")
    mock_category_repo.get_by_name.return_value = None
    
    # Act & Assert
    with pytest.raises(ValidationError, match="Invalid type"):
        await category_service.create_category(data)


# # ============================================================================
# # Testes do Service - update_category
# # ============================================================================

# @pytest.mark.asyncio
# async def test_update_category_success(
#     category_service,
#     mock_category_repo,
#     sample_category
# ):
#     """Testa atualização de categoria com sucesso."""
#     # Arrange
#     update_data = CategoryUpdate(name="Comida")
#     mock_category_repo.get_by_id.return_value = sample_category
#     mock_category_repo.get_by_name.return_value = None  # Nome disponível
#     mock_category_repo.update_from_schema.return_value = sample_category
    
#     # Act
#     result = await category_service.update_category(1, update_data)
    
#     # Assert
#     mock_category_repo.get_by_id.assert_called_once_with(1)
#     mock_category_repo.update_from_schema.assert_called_once()


# @pytest.mark.asyncio
# async def test_update_category_not_found(category_service, mock_category_repo):
#     """Testa atualização de categoria inexistente."""
#     # Arrange
#     update_data = CategoryUpdate(name="Test")
#     mock_category_repo.get_by_id.side_effect = NotFound("Category not found")
    
#     # Act & Assert
#     with pytest.raises(NotFound):
#         await category_service.update_category(999, update_data)


# @pytest.mark.asyncio
# async def test_update_category_duplicate_name(
#     category_service,
#     mock_category_repo,
#     sample_category
# ):
#     """Testa atualização com nome que já existe em outra categoria."""
#     # Arrange
#     update_data = CategoryUpdate(name="Transporte")
#     other_category = TransactionCategory(
#         id=2,
#         name="Transporte",
#         type=TransactionType.EXPENSE,
#     )
    
#     mock_category_repo.get_by_id.return_value = sample_category
#     mock_category_repo.get_by_name.return_value = other_category  # Nome já usado
    
#     # Act & Assert
#     with pytest.raises(CategoryAlreadyExists):
#         await category_service.update_category(1, update_data)


# @pytest.mark.asyncio
# async def test_update_category_same_name(
#     category_service,
#     mock_category_repo,
#     sample_category
# ):
#     """Testa atualização mantendo o mesmo nome (não deve dar erro)."""
#     # Arrange
#     update_data = CategoryUpdate(name="Alimentação")  # Mesmo nome
#     mock_category_repo.get_by_id.return_value = sample_category
#     mock_category_repo.update_from_schema.return_value = sample_category
    
#     # Act
#     result = await category_service.update_category(1, update_data)
    
#     # Assert
#     # Não deve verificar duplicata pois é o mesmo nome
#     mock_category_repo.get_by_name.assert_not_called()


# ============================================================================
# Testes do Service - delete_category
# ============================================================================

@pytest.mark.asyncio
async def test_delete_category_success(category_service, mock_category_repo):
    """Testa deleção de categoria com sucesso."""
    # Arrange
    mock_category_repo.delete_by_id.return_value = None
    
    # Act
    await category_service.delete_category(1)
    
    # Assert
    mock_category_repo.delete_by_id.assert_called_once_with(1)


@pytest.mark.asyncio
async def test_delete_category_not_found(category_service, mock_category_repo):
    """Testa deleção de categoria inexistente."""
    # Arrange
    mock_category_repo.delete_by_id.side_effect = NotFound("Category not found")
    
    # Act & Assert
    with pytest.raises(NotFound):
        await category_service.delete_category(999)


# ============================================================================
# Testes do Service - search_categories
# ============================================================================

@pytest.mark.asyncio
async def test_search_categories_success(
    category_service,
    mock_category_repo,
    sample_category
):
    """Testa busca de categorias por termo."""
    # Arrange
    mock_category_repo.get_list.return_value = [sample_category]
    
    # Act
    result = await category_service.search_categories("alim", limit=10)
    
    # Assert
    assert len(result) == 1
    assert result[0].name == "Alimentação"
    
    # Verifica que foi chamado com os filtros corretos
    call_args = mock_category_repo.get_list.call_args
    assert call_args.kwargs["limit"] == 10
    filters = call_args.kwargs["filters"]
    assert filters.name_contains == "alim"


@pytest.mark.asyncio
async def test_search_categories_no_results(category_service, mock_category_repo):
    """Testa busca sem resultados."""
    # Arrange
    mock_category_repo.get_list.return_value = []
    
    # Act
    result = await category_service.search_categories("xyz")
    
    # Assert
    assert len(result) == 0


# ============================================================================
# Testes de Integração (Repository Real - Opcional)
# ============================================================================

# Estes testes precisam de um banco de dados de teste configurado

@pytest.mark.integration
@pytest.mark.asyncio
async def test_integration_create_and_get_category(db_session):
    """Teste de integração: criar e buscar categoria."""
    # Este teste requer configuração de banco de teste
    # db_session seria uma fixture que fornece uma sessão real
    
    repo = CategoryRepository(db_session)
    
    # Criar
    data = CategoryCreate(
        name="Test Category",
        type=TransactionType.EXPENSE,
        color="#FF0000",
    )
    category = await repo.create(data)
    
    # Buscar
    found = await repo.get_by_id(category.id)
    
    # Assert
    assert found.name == "Test Category"
    assert found.type == TransactionType.EXPENSE


# ============================================================================
# Testes Parametrizados
# ============================================================================

@pytest.mark.parametrize("category_type,expected_count", [
    (TransactionType.INCOME, 5),
    (TransactionType.EXPENSE, 10),
])
@pytest.mark.asyncio
async def test_get_categories_by_type_parametrized(
    category_service,
    mock_category_repo,
    category_type,
    expected_count
):
    """Testa busca por tipo com múltiplos casos."""
    # Arrange
    mock_categories = [
        MagicMock(spec=TransactionCategory)
        for _ in range(expected_count)
    ]
    mock_category_repo.get_by_type.return_value = mock_categories
    
    # Act
    result = await category_service.get_categories_by_type(category_type)
    
    # Assert
    assert len(result) == expected_count


@pytest.mark.parametrize("name,should_raise", [
    ("", True),
    ("  ", True),
    ("\n\t", True),
    ("Valid Name", False),
])
@pytest.mark.asyncio
async def test_create_category_name_validation(
    category_service,
    mock_category_repo,
    name,
    should_raise
):
    """Testa validação de nome com múltiplos casos."""
    # Arrange
    data = CategoryCreate(name=name, type=TransactionType.EXPENSE, color="#FF0000")
    mock_category_repo.get_by_name.return_value = None
    mock_category_repo.create.return_value = MagicMock(spec=TransactionCategory)
    
    # Act & Assert
    if should_raise:
        with pytest.raises(ValidationError):
            await category_service.create_category(data)
    else:
        result = await category_service.create_category(data)
        assert result is not None
