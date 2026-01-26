"""Testes para endpoints de transações públicas."""

from httpx import HTTPStatusError
import pytest

from app.core.config import settings
from app.modules.transactions.schemas import TransactionCreate
from app.modules.categories.schemas import CategoryCreate
from app.modules.transactions.model import Transaction
from app.modules.types import TransactionType


@pytest.fixture
async def expense_category(categories):
    """Cria uma categoria de despesa para testes."""
    category = CategoryCreate(
        name="Alimentação Test",
        type=TransactionType.EXPENSE,
        color="#FF5733",
    )
    response = await categories.create(payload=category.model_dump())
    return response.json()["id"]


@pytest.fixture
async def income_category(categories):
    """Cria uma categoria de receita para testes."""
    category = CategoryCreate(
        name="Salário Test",
        type=TransactionType.INCOME,
        color="#33FF57",
    )
    response = await categories.create(payload=category.model_dump())
    return response.json()["id"]


@pytest.mark.asyncio
async def test_list_transactions_empty(transactions_as_user):
    """Deve retornar lista vazia quando usuário não tem transações."""
    response = await transactions_as_user.paginate()
    
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 0
    assert data["items"] == []
    assert data["page"] == 1
    assert data["page_size"] == 20


@pytest.mark.asyncio
async def test_create_transaction_success(transactions_as_user, expense_category):
    """Deve criar uma transação com sucesso."""
    payload = {
        "category_id": expense_category,
        "amount": 100.0,
        "type": "expense",
        "description": "Compra de alimentos",
        "transaction_date": "2026-01-26",
    }
    
    response = await transactions_as_user.create(payload=payload)
    
    assert response.status_code == 201
    data = response.json()
    assert data["id"] is not None
    assert float(data["amount"]) == 100.00
    assert data["type"] == "expense"
    assert data["description"] == "Compra de alimentos"


@pytest.mark.asyncio
async def test_list_transactions_with_created_transaction(transactions_as_user, expense_category):
    """Deve listar transações criadas pelo usuário."""
    # Criar uma transação
    payload = {
        "category_id": expense_category,
        "amount": 50.0,
        "type": "expense",
        "description": "Teste",
        "transaction_date": "2026-01-26",
    }
    await transactions_as_user.create(payload=payload)
    
    # Listar transações
    response = await transactions_as_user.paginate()
    
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 1
    assert len(data["items"]) == 1
    assert float(data["items"][0]["amount"]) == 50.00


@pytest.mark.asyncio
async def test_get_transaction_success(transactions_as_user, expense_category):
    """Deve obter uma transação específica."""
    # Criar transação
    create_payload = {
        "category_id": expense_category,
        "amount": 75.0,
        "type": "expense",
        "description": "Teste GET",
        "transaction_date": "2026-01-26",
    }
    create_response = await transactions_as_user.create(payload=create_payload)
    transaction_id = create_response.json()["id"]
    
    # Obter transação
    response = await transactions_as_user.get_by_id(transaction_id=transaction_id)
    
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == transaction_id
    assert float(data["amount"]) == 75.0


@pytest.mark.asyncio
async def test_get_transaction_not_found(transactions_as_user):
    """Deve retornar 404 quando transação não existe."""

    with pytest.raises(HTTPStatusError) as exc_info:
        await transactions_as_user.get_by_id(transaction_id=9999)
    
    assert exc_info.value.response.status_code == 404


@pytest.mark.asyncio
async def test_update_transaction_success(transactions_as_user, expense_category):
    """Deve atualizar uma transação."""
    # Criar transação
    create_payload = {
        "category_id": expense_category,
        "amount": 100.0,
        "type": "expense",
        "description": "Original",
        "transaction_date": "2026-01-26",
    }
    create_response = await transactions_as_user.create(payload=create_payload)
    transaction_id = create_response.json()["id"]
    
    # Atualizar transação
    update_payload = {
        "amount": 150.0,
        "description": "Atualizado",
    }
    response = await transactions_as_user.update(
        transaction_id=transaction_id,
        payload=update_payload
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == transaction_id
    assert float(data["amount"]) == 150.0
    assert data["description"] == "Atualizado"


@pytest.mark.asyncio
async def test_delete_transaction_success(transactions_as_user, expense_category):
    """Deve deletar uma transação."""
    # Criar transação
    create_payload = {
        "category_id": expense_category,
        "amount": 100.0,
        "type": "expense",
        "description": "Para deletar",
        "transaction_date": "2026-01-26",
    }
    create_response = await transactions_as_user.create(payload=create_payload)
    transaction_id = create_response.json()["id"]
    
    # Deletar transação
    response = await transactions_as_user.delete(transaction_id=transaction_id)
    
    assert response.status_code == 200
    
    # Verificar que foi deletada
    with pytest.raises(HTTPStatusError) as exc_info:
        await transactions_as_user.get_by_id(transaction_id=transaction_id)
    assert exc_info.value.response.status_code == 404


@pytest.mark.asyncio
async def test_create_transaction_invalid_amount(transactions_as_user, expense_category):
    """Deve rejeitar transação com amount inválido."""
    payload = {
        "category_id": expense_category,
        "amount": -100.0,  # Quantidade negativa
        "type": "expense",
        "description": "Teste",
        "transaction_date": "2026-01-26",
    }

    with pytest.raises(HTTPStatusError) as exc_info:
        await transactions_as_user.create(payload=payload)    
    
    assert exc_info.value.response.status_code == 422  # Validation error


@pytest.mark.asyncio
async def test_create_transaction_missing_required_field(transactions_as_user):
    """Deve rejeitar transação com campo obrigatório ausente."""
    payload = {
        # Sem category_id
        "amount": 100.0,
        "type": "expense",
        "description": "Teste",
        "transaction_date": "2026-01-26",
    }
    
    with pytest.raises(HTTPStatusError) as exc_info:
        await transactions_as_user.create(payload=payload)
    
    assert exc_info.value.response.status_code == 422  # Validation error


@pytest.mark.asyncio
async def test_list_transactions_with_pagination(transactions_as_user, expense_category):
    """Deve listar transações com paginação."""
    # Criar 5 transações
    for i in range(5):
        payload = {
            "category_id": expense_category,
            "amount": 10.0 * (i + 1),
            "type": "expense",
            "description": f"Transação {i+1}",
            "transaction_date": "2026-01-26",
        }
        await transactions_as_user.create(payload=payload)
    
    # Listar primeira página com 2 itens
    response = await transactions_as_user.paginate(
        params=dict(
            page=1,
            page_size=2,
        )
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 5
    assert len(data["items"]) == 2
    assert data["page"] == 1
    assert data["page_size"] == 2
    
    # Listar segunda página
    response = await transactions_as_user.paginate(
        params=dict(
            page=2,
            page_size=2,
        )
    )
    data = response.json()
    assert len(data["items"]) == 2
    assert data["page"] == 2


@pytest.mark.asyncio
async def test_user_can_only_see_own_transactions(transactions_as_user, expense_category, user_create):
    """Um usuário deve ver apenas suas próprias transações."""
    # Usuário 1 cria uma transação
    payload = {
        "category_id": expense_category,
        "amount": 100.0,
        "type": "expense",
        "description": "Transação do usuário 1",
        "transaction_date": "2026-01-26",
    }
    await transactions_as_user.create(payload=payload)
    
    # Verificar que usuário 1 vê 1 transação
    response = await transactions_as_user.paginate()
    assert response.json()["total"] == 1


@pytest.mark.asyncio
async def test_create_income_transaction(transactions_as_user, income_category):
    """Deve criar uma transação de receita."""
    payload = {
        "category_id": income_category,
        "amount": 5000.0,
        "type": "income",
        "description": "Salário",
        "transaction_date": "2026-01-26",
    }
    
    response = await transactions_as_user.create(payload=payload)
    
    assert response.status_code == 201
    data = response.json()
    assert data["type"] == "income"
    assert float(data["amount"]) == 5000.0
