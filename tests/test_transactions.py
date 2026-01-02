"""Testes completos para endpoints de transações com ambas autenticações."""

from datetime import datetime, timedelta
import pytest
from httpx import HTTPStatusError
from faker import Faker

from app.schemas.transactions import (
    TransactionCreate,
    TransactionRead,
    TransactionUpdate,
)
from app.schemas.categories import CategoryCreate
from app.models.transaction_type import TransactionType

from tests.api_clients.transactions import Transactions

fake = Faker('pt_BR')


# ============================================================================
# Fixtures de Categorias
# ============================================================================

@pytest.fixture
async def expense_category(categories) -> int:
    """Cria uma categoria de despesa usando bot secret."""
    category = CategoryCreate(
        name="Alimentação",
        type=TransactionType.EXPENSE,
        color="#FF5733",
    )
    response = await categories.create(payload=category.model_dump())
    return response.json()["id"]


@pytest.fixture
async def income_category(categories) -> int:
    """Cria uma categoria de receita usando bot secret."""
    category = CategoryCreate(
        name="Salário",
        type=TransactionType.INCOME,
        color="#33FF57",
    )
    response = await categories.create(payload=category.model_dump())
    return response.json()["id"]


@pytest.fixture
def transaction_create_expense(expense_category: int) -> TransactionCreate:
    """Dados válidos para criar transação de despesa."""
    return TransactionCreate(
        amount=150.50,
        description="Compras no supermercado",
        type=TransactionType.EXPENSE,
        transaction_date=datetime.now(),
        category_id=expense_category,
    )


@pytest.fixture
def transaction_create_income(income_category: int) -> TransactionCreate:
    """Dados válidos para criar transação de receita."""
    return TransactionCreate(
        amount=5000.00,
        description="Salário mensal",
        type=TransactionType.INCOME,
        transaction_date=datetime.now(),
        category_id=income_category,
    )


# ============================================================================
# Testes de Criação - Bot Secret
# ============================================================================

@pytest.mark.auth_bot
async def test_create_transaction_expense_with_bot(
    transactions: Transactions,
    transaction_create_expense: TransactionCreate,
    test_user: dict,
):
    """Testa criação de transação de despesa usando bot secret."""

    transaction_create_expense.user_id = test_user['id']
    response = await transactions.create(
        payload=transaction_create_expense,
    )
    
    # Assert
    assert response.status_code == 201
    transaction = TransactionRead.model_validate(response.json())
    assert transaction.amount == transaction_create_expense.amount
    assert transaction.description == transaction_create_expense.description
    assert transaction.type == TransactionType.EXPENSE
    assert transaction.category.id == transaction_create_expense.category_id
    assert transaction.id > 0
    assert transaction.user_id == test_user['id']


@pytest.mark.auth_bot
async def test_create_transaction_income_with_bot(
    transactions: Transactions,
    transaction_create_income: TransactionCreate,
    test_user: dict,
):
    """Testa criação de transação de receita usando bot secret."""
    
    transaction_create_income.user_id = test_user['id']
    response = await transactions.create(
        payload=transaction_create_income
    )
    
    # Assert
    assert response.status_code == 201
    transaction = TransactionRead.model_validate(response.json())
    assert transaction.amount == transaction_create_income.amount
    assert transaction.type == TransactionType.INCOME


@pytest.mark.auth_bot
async def test_bot_without_user_id(
    transactions: Transactions,
    transaction_create_expense: TransactionCreate,
):
    """Bot pode especificar user_id na criação."""
    
    transaction_create_expense.user_id = None
    
    with pytest.raises(HTTPStatusError) as exc_info:
        await transactions.create(
            payload=transaction_create_expense
        )
    
    response = exc_info.value.response
    assert response.status_code == 400


# ============================================================================
# Testes de Criação - JWT User
# ============================================================================

@pytest.mark.auth_jwt
async def test_create_transaction_expense_with_jwt_user(
    transactions_as_user,
    transaction_create_expense: TransactionCreate,
    test_user: dict,
):
    """Usuário autenticado cria transação para si mesmo."""
    # Act
    response = await transactions_as_user.create(
        payload=transaction_create_expense.model_dump(mode='json')
    )
    
    # Assert
    assert response.status_code == 201
    transaction = TransactionRead.model_validate(response.json())
    assert transaction.amount == transaction_create_expense.amount
    assert transaction.user_id == test_user["id"]


@pytest.mark.auth_jwt
async def test_user_cannot_specify_different_user_id(
    transactions_as_user,
    transaction_create_expense: TransactionCreate,
):
    """Usuário não pode criar transação para outro usuário."""
    # Arrange
    transaction_create_expense.user_id = 999
    
    # Act & Assert
    with pytest.raises(HTTPStatusError) as exc_info:
        await transactions_as_user.create(
            payload=transaction_create_expense.model_dump(mode='json', exclude_unset=True)
        )
    
    assert exc_info.value.response.status_code in [403, 422]


@pytest.mark.auth_jwt
async def test_create_transaction_income_with_jwt_user(
    transactions_as_user,
    transaction_create_income: TransactionCreate,
    test_user: dict,
):
    """Usuário cria transação de receita."""
    # Act
    response = await transactions_as_user.create(
        payload=transaction_create_income.model_dump(mode='json')
    )
    
    # Assert
    assert response.status_code == 201
    transaction = TransactionRead.model_validate(response.json())
    assert transaction.type == TransactionType.INCOME
    assert transaction.user_id == test_user["id"]


# ============================================================================
# Testes de Validação
# ============================================================================

@pytest.mark.auth_bot
async def test_create_transaction_missing_amount(
    transactions: Transactions,
    expense_category: int,
):
    """Testa criação sem valor."""
    # Arrange
    invalid_data = {
        "description": "Test",
        "type": "expense",
        "category_id": expense_category,
    }
    
    # Assert
    with pytest.raises(HTTPStatusError) as exc_info:
        await transactions.create(payload=invalid_data)
    
    assert exc_info.value.response.status_code == 422


@pytest.mark.auth_bot
async def test_create_transaction_negative_amount(
    transactions: Transactions,
    expense_category: int,
):
    """Testa criação com valor negativo."""
    # Arrange
    invalid_data = {
        "amount": -100.00,
        "description": "Test",
        "type": "expense",
        "category_id": expense_category,
        "transaction_date": datetime.now().isoformat(),
    }
    
    # Assert
    with pytest.raises(HTTPStatusError) as exc_info:
        await transactions.create(payload=invalid_data)
    
    assert exc_info.value.response.status_code == 422


@pytest.mark.auth_bot
async def test_create_transaction_zero_amount(
    transactions: Transactions,
    expense_category: int,
):
    """Testa criação com valor zero."""
    # Arrange
    invalid_data = {
        "amount": 0,
        "description": "Test",
        "type": "expense",
        "category_id": expense_category,
        "transaction_date": datetime.now().isoformat(),
    }
    
    # Assert
    with pytest.raises(HTTPStatusError) as exc_info:
        await transactions.create(payload=invalid_data)
    
    assert exc_info.value.response.status_code == 422


@pytest.mark.auth_bot
async def test_create_transaction_invalid_category(transactions):
    """Testa criação com categoria inexistente."""
    # Arrange
    invalid_data = {
        "amount": 100.00,
        "description": "Test",
        "type": "expense",
        "category_id": 99999,
        "transaction_date": datetime.now().isoformat(),
    }
    
    # Assert
    with pytest.raises(HTTPStatusError) as exc_info:
        await transactions.create(payload=invalid_data)
    
    assert exc_info.value.response.status_code in [404, 422]


@pytest.mark.auth_bot
async def test_create_transaction_type_mismatch(
    transactions: Transactions,
    income_category: int,
):
    """Testa criação com tipo diferente da categoria."""
    # Arrange - categoria é INCOME, mas tipo é EXPENSE
    invalid_data = {
        "amount": 100.00,
        "description": "Test",
        "type": "expense",
        "category_id": income_category,
        "transaction_date": datetime.now().isoformat(),
    }
    
    # Assert
    with pytest.raises(HTTPStatusError) as exc_info:
        await transactions.create(payload=invalid_data)
    
    assert exc_info.value.response.status_code in [400, 422]


# ============================================================================
# Testes de Listagem - Bot Secret
# ============================================================================

@pytest.mark.auth_bot
async def test_list_transactions_with_bot(
    transactions: Transactions,
    transaction_create_expense: TransactionCreate,
):
    """Bot pode listar todas as transações."""
    # Arrange - cria algumas transações
    for i in range(3):
        await transactions.create(
            payload=transaction_create_expense.model_dump(mode='json')
        )
    
    # Act
    response = await transactions.list()
    
    # Assert
    assert response.status_code == 200
    data = response.json()
    assert "items" in data
    assert "total" in data
    assert len(data["items"]) >= 3


@pytest.mark.auth_bot
async def test_list_transactions_empty_bot(transactions):
    """Listagem vazia com bot secret."""
    # Act
    response = await transactions.list()
    
    # Assert
    assert response.status_code == 200
    data = response.json()
    assert "items" in data
    assert isinstance(data["items"], list)


# ============================================================================
# Testes de Listagem - JWT User
# ============================================================================

@pytest.mark.auth_jwt
async def test_list_transactions_with_jwt_user(
    transactions_as_user,
    transaction_create_expense: TransactionCreate,
    test_user: dict,
):
    """Usuário lista apenas suas transações."""
    # Arrange - cria transações como usuário
    for i in range(3):
        await transactions_as_user.create(
            payload=transaction_create_expense.model_dump(mode='json')
        )
    
    # Act
    response = await transactions_as_user.list()
    
    # Assert
    assert response.status_code == 200
    data = response.json()
    
    # Verifica que todas são do usuário
    for item in data["items"]:
        assert item["user_id"] == test_user["id"]


@pytest.mark.auth_jwt
async def test_user_only_sees_own_transactions(
    transactions: Transactions,
    transactions_as_user,
    transaction_create_expense: TransactionCreate,
    test_user: dict,
):
    """Usuário não vê transações de outros usuários."""
    # Arrange - bot cria transação para outro usuário
    other_user_tx = transaction_create_expense.model_copy()
    other_user_tx.user_id = 999
    await transactions.create(
        payload=other_user_tx.model_dump(mode='json', exclude_unset=True)
    )
    
    # Usuário cria sua própria transação
    await transactions_as_user.create(
        payload=transaction_create_expense.model_dump(mode='json')
    )
    
    # Act - lista como usuário
    response = await transactions_as_user.list()
    
    # Assert - não vê transações de outros
    data = response.json()
    for item in data["items"]:
        assert item["user_id"] == test_user["id"]
        assert item["user_id"] != 999


# ============================================================================
# Testes de Filtros
# ============================================================================

@pytest.mark.auth_bot
async def test_list_transactions_with_type_filter(
    transactions: Transactions,
    transaction_create_expense: TransactionCreate,
    transaction_create_income: TransactionCreate,
):
    """Testa filtro por tipo."""
    # Arrange
    await transactions.create(
        payload=transaction_create_expense.model_dump(mode='json')
    )
    await transactions.create(
        payload=transaction_create_income.model_dump(mode='json')
    )
    
    # Act - filtra por expense
    response = await transactions.list(params={"type": "expense"})
    
    # Assert
    data = response.json()
    for item in data["items"]:
        if item.get("type"):
            assert item["type"] == "expense"


@pytest.mark.auth_jwt
async def test_list_transactions_with_date_range_user(
    transactions_as_user,
    transaction_create_expense: TransactionCreate,
):
    """Usuário filtra por período."""
    # Arrange
    today = datetime.now()
    yesterday = today - timedelta(days=1)
    
    transaction_create_expense.transaction_date = yesterday
    await transactions_as_user.create(
        payload=transaction_create_expense.model_dump(mode='json')
    )
    
    # Act
    response = await transactions_as_user.list(params={
        "start_date": yesterday.date().isoformat(),
        "end_date": today.date().isoformat(),
    })
    
    # Assert
    assert response.status_code == 200
    data = response.json()
    assert len(data["items"]) >= 1


@pytest.mark.auth_bot
async def test_list_transactions_pagination(
    transactions: Transactions,
    transaction_create_expense: TransactionCreate,
):
    """Testa paginação."""
    # Arrange - cria várias transações
    for i in range(25):
        await transactions.create(
            payload=transaction_create_expense.model_dump(mode='json')
        )
    
    # Act
    response = await transactions.list(params={"page": 1, "page_size": 10})
    
    # Assert
    assert response.status_code == 200
    data = response.json()
    assert data["page"] == 1
    assert len(data["items"]) <= 10


# ============================================================================
# Testes de Busca por ID - Bot
# ============================================================================

@pytest.mark.auth_bot
async def test_get_transaction_by_id_with_bot(
    transactions: Transactions,
    transaction_create_expense: TransactionCreate,
):
    """Bot busca transação por ID."""
    # Arrange
    create_response = await transactions.create(
        payload=transaction_create_expense.model_dump(mode='json')
    )
    transaction = TransactionRead.model_validate(create_response.json())
    
    # Act
    response = await transactions.get_by_id(transaction_id=transaction.id)
    
    # Assert
    assert response.status_code == 200
    found = TransactionRead.model_validate(response.json())
    assert found.id == transaction.id
    assert found.amount == transaction.amount


@pytest.mark.auth_bot
async def test_get_transaction_not_found_bot(transactions):
    """Bot tenta buscar transação inexistente."""
    # Assert
    with pytest.raises(HTTPStatusError) as exc_info:
        await transactions.get_by_id(transaction_id=99999)
    
    assert exc_info.value.response.status_code == 404


# ============================================================================
# Testes de Busca por ID - JWT User
# ============================================================================

@pytest.mark.auth_jwt
async def test_get_transaction_by_id_with_jwt_user(
    transactions_as_user,
    transaction_create_expense: TransactionCreate,
):
    """Usuário busca sua própria transação."""
    # Arrange
    create_response = await transactions_as_user.create(
        payload=transaction_create_expense.model_dump(mode='json')
    )
    transaction = TransactionRead.model_validate(create_response.json())
    
    # Act
    response = await transactions_as_user.get_by_id(transaction_id=transaction.id)
    
    # Assert
    assert response.status_code == 200
    found = TransactionRead.model_validate(response.json())
    assert found.id == transaction.id


@pytest.mark.auth_jwt
async def test_user_cannot_get_other_user_transaction(
    transactions: Transactions,
    transactions_as_user,
    transaction_create_expense: TransactionCreate,
):
    """Usuário não pode buscar transação de outro usuário."""
    # Arrange - bot cria transação para outro usuário
    other_tx = transaction_create_expense.model_copy()
    other_tx.user_id = 999
    create_response = await transactions.create(
        payload=other_tx.model_dump(mode='json', exclude_unset=True)
    )
    other_transaction_id = create_response.json()["id"]
    
    # Act & Assert
    with pytest.raises(HTTPStatusError) as exc_info:
        await transactions_as_user.get_by_id(transaction_id=other_transaction_id)
    
    assert exc_info.value.response.status_code in [403, 404]


# ============================================================================
# Testes de Atualização - Bot
# ============================================================================

@pytest.mark.auth_bot
async def test_update_transaction_with_bot(
    transactions: Transactions,
    transaction_create_expense: TransactionCreate,
):
    """Bot atualiza transação."""
    # Arrange
    create_response = await transactions.create(
        payload=transaction_create_expense.model_dump(mode='json')
    )
    transaction = TransactionRead.model_validate(create_response.json())
    
    # Act
    update_data = TransactionUpdate(
        amount=200.00,
        description="Descrição atualizada",
    )
    response = await transactions.update(
        transaction_id=transaction.id,
        payload=update_data.model_dump(exclude_unset=True)
    )
    
    # Assert
    assert response.status_code == 200
    updated = TransactionRead.model_validate(response.json())
    assert updated.amount == 200.00
    assert updated.description == "Descrição atualizada"


@pytest.mark.auth_bot
async def test_update_transaction_partial_bot(
    transactions: Transactions,
    transaction_create_expense: TransactionCreate,
):
    """Bot faz atualização parcial."""
    # Arrange
    create_response = await transactions.create(
        payload=transaction_create_expense.model_dump(mode='json')
    )
    transaction = TransactionRead.model_validate(create_response.json())
    original_description = transaction.description
    
    # Act - atualiza apenas valor
    update_data = TransactionUpdate(amount=300.00)
    response = await transactions.update(
        transaction_id=transaction.id,
        payload=update_data.model_dump(exclude_unset=True)
    )
    
    # Assert
    updated = TransactionRead.model_validate(response.json())
    assert updated.amount == 300.00
    assert updated.description == original_description


# ============================================================================
# Testes de Atualização - JWT User
# ============================================================================

@pytest.mark.auth_jwt
async def test_update_transaction_with_jwt_user(
    transactions_as_user,
    transaction_create_expense: TransactionCreate,
):
    """Usuário atualiza sua própria transação."""
    # Arrange
    create_response = await transactions_as_user.create(
        payload=transaction_create_expense.model_dump(mode='json')
    )
    transaction = TransactionRead.model_validate(create_response.json())
    
    # Act
    update_data = TransactionUpdate(amount=250.00)
    response = await transactions_as_user.update(
        transaction_id=transaction.id,
        payload=update_data.model_dump(exclude_unset=True)
    )
    
    # Assert
    assert response.status_code == 200
    updated = TransactionRead.model_validate(response.json())
    assert updated.amount == 250.00


@pytest.mark.auth_jwt
async def test_user_cannot_update_other_user_transaction(
    transactions: Transactions,
    transactions_as_user,
    transaction_create_expense: TransactionCreate,
):
    """Usuário não pode atualizar transação de outro."""
    # Arrange - bot cria para outro usuário
    other_tx = transaction_create_expense.model_copy()
    other_tx.user_id = 999
    create_response = await transactions.create(
        payload=other_tx.model_dump(mode='json', exclude_unset=True)
    )
    other_transaction_id = create_response.json()["id"]
    
    # Act & Assert
    update_data = TransactionUpdate(amount=100.00)
    with pytest.raises(HTTPStatusError) as exc_info:
        await transactions_as_user.update(
            transaction_id=other_transaction_id,
            payload=update_data.model_dump(exclude_unset=True)
        )
    
    assert exc_info.value.response.status_code in [403, 404]


# ============================================================================
# Testes de Deleção - Bot
# ============================================================================

@pytest.mark.auth_bot
async def test_delete_transaction_with_bot(
    transactions: Transactions,
    transaction_create_expense: TransactionCreate,
):
    """Bot deleta transação."""
    # Arrange
    create_response = await transactions.create(
        payload=transaction_create_expense.model_dump(mode='json')
    )
    transaction = TransactionRead.model_validate(create_response.json())
    
    # Act
    response = await transactions.delete(transaction_id=transaction.id)
    
    # Assert
    assert response.status_code == 200
    
    # Verifica que não existe mais
    with pytest.raises(HTTPStatusError) as exc_info:
        await transactions.get_by_id(transaction_id=transaction.id)
    assert exc_info.value.response.status_code == 404


@pytest.mark.auth_bot
async def test_delete_transaction_not_found_bot(transactions):
    """Bot tenta deletar transação inexistente."""
    # Assert
    with pytest.raises(HTTPStatusError) as exc_info:
        await transactions.delete(transaction_id=99999)
    
    assert exc_info.value.response.status_code == 404


# ============================================================================
# Testes de Deleção - JWT User
# ============================================================================

@pytest.mark.auth_jwt
async def test_delete_transaction_with_jwt_user(
    transactions_as_user,
    transaction_create_expense: TransactionCreate,
):
    """Usuário deleta sua própria transação."""
    # Arrange
    create_response = await transactions_as_user.create(
        payload=transaction_create_expense.model_dump(mode='json')
    )
    transaction = TransactionRead.model_validate(create_response.json())
    
    # Act
    response = await transactions_as_user.delete(transaction_id=transaction.id)
    
    # Assert
    assert response.status_code == 200


@pytest.mark.auth_jwt
async def test_user_cannot_delete_other_user_transaction(
    transactions: Transactions,
    transactions_as_user,
    transaction_create_expense: TransactionCreate,
):
    """Usuário não pode deletar transação de outro."""
    # Arrange
    other_tx = transaction_create_expense.model_copy()
    other_tx.user_id = 999
    create_response = await transactions.create(
        payload=other_tx.model_dump(mode='json', exclude_unset=True)
    )
    other_transaction_id = create_response.json()["id"]
    
    # Act & Assert
    with pytest.raises(HTTPStatusError) as exc_info:
        await transactions_as_user.delete(transaction_id=other_transaction_id)
    
    assert exc_info.value.response.status_code in [403, 404]


# ============================================================================
# Testes de Autorização
# ============================================================================

async def test_unauthorized_without_credentials(client):
    """Requisição sem credenciais falha."""
    # Act & Assert
    with pytest.raises(HTTPStatusError) as exc_info:
        response = await client.get('/transactions/')
        response.raise_for_status()
    
    assert exc_info.value.response.status_code == 401


async def test_both_auth_methods_create_transactions(
    transactions: Transactions,
    transactions_as_user,
    transaction_create_expense: TransactionCreate,
):
    """Ambos métodos de autenticação funcionam."""
    # Act
    response_bot = await transactions.create(
        payload=transaction_create_expense.model_dump(mode='json')
    )
    response_jwt = await transactions_as_user.create(
        payload=transaction_create_expense.model_dump(mode='json')
    )
    
    # Assert
    assert response_bot.status_code == 201
    assert response_jwt.status_code == 201


# ============================================================================
# Testes de Integração (Fluxo Completo)
# ============================================================================

@pytest.mark.integration
async def test_complete_transaction_lifecycle_bot(
    transactions: Transactions,
    transaction_create_expense: TransactionCreate,
):
    """Ciclo completo com bot: criar → buscar → atualizar → deletar."""
    # 1. Criar
    create_response = await transactions.create(
        payload=transaction_create_expense.model_dump(mode='json')
    )
    assert create_response.status_code == 201
    transaction = TransactionRead.model_validate(create_response.json())
    
    # 2. Buscar
    get_response = await transactions.get_by_id(transaction_id=transaction.id)
    assert get_response.status_code == 200
    
    # 3. Atualizar
    update_data = TransactionUpdate(amount=250.00)
    update_response = await transactions.update(
        transaction_id=transaction.id,
        payload=update_data.model_dump(exclude_unset=True)
    )
    assert update_response.status_code == 200
    
    # 4. Listar
    list_response = await transactions.list()
    assert list_response.status_code == 200
    
    # 5. Deletar
    delete_response = await transactions.delete(transaction_id=transaction.id)
    assert delete_response.status_code == 200
    
    # 6. Verificar que não existe
    with pytest.raises(HTTPStatusError):
        await transactions.get_by_id(transaction_id=transaction.id)


@pytest.mark.integration
@pytest.mark.auth_jwt
async def test_complete_transaction_lifecycle_user(
    transactions_as_user,
    transaction_create_expense: TransactionCreate,
):
    """Ciclo completo com JWT user."""
    # 1. Criar
    create_response = await transactions_as_user.create(
        payload=transaction_create_expense.model_dump(mode='json')
    )
    assert create_response.status_code == 201
    transaction = TransactionRead.model_validate(create_response.json())
    
    # 2. Buscar
    get_response = await transactions_as_user.get_by_id(
        transaction_id=transaction.id
    )
    assert get_response.status_code == 200
    
    # 3. Atualizar
    update_data = TransactionUpdate(description="Atualizado pelo usuário")
    update_response = await transactions_as_user.update(
        transaction_id=transaction.id,
        payload=update_data.model_dump(exclude_unset=True)
    )
    assert update_response.status_code == 200
    
    # 4. Listar
    list_response = await transactions_as_user.list()
    assert list_response.status_code == 200
    
    # 5. Deletar
    delete_response = await transactions_as_user.delete(
        transaction_id=transaction.id
    )
    assert delete_response.status_code == 200


# ============================================================================
# Testes Parametrizados
# ============================================================================

@pytest.mark.parametrize("amount,expected_valid", [
    (0.01, True),
    (100.00, True),
    (999999.99, True),
    (0, False),
    (-10.00, False),
])
@pytest.mark.auth_bot
async def test_create_transaction_amount_validation(
    transactions: Transactions,
    expense_category: int,
    amount: float,
    expected_valid: bool,
):
    """Valida diferentes valores de transação."""
    # Arrange
    data = {
        "amount": amount,
        "description": "Test",
        "type": "expense",
        "category_id": expense_category,
        "transaction_date": datetime.now().isoformat(),
    }
    
    # Act & Assert
    if expected_valid:
        response = await transactions.create(payload=data)
        assert response.status_code == 201
    else:
        with pytest.raises(HTTPStatusError) as exc_info:
            await transactions.create(payload=data)
        assert exc_info.value.response.status_code == 422


@pytest.mark.parametrize("description", [
    "Compra simples",
    "A" * 500,
    "Café ☕ no centro",
    "Compra & Venda",
])
@pytest.mark.auth_bot
async def test_create_transaction_various_descriptions(
    transactions: Transactions,
    expense_category: int,
    description: str,
):
    """Testa várias descrições."""
    # Arrange
    data = {
        "amount": 100.00,
        "description": description,
        "type": "expense",
        "category_id": expense_category,
        "transaction_date": datetime.now().isoformat(),
    }
    
    # Act
    response = await transactions.create(payload=data)
    
    # Assert
    assert response.status_code == 201
    transaction = TransactionRead.model_validate(response.json())
    assert transaction.description == description
