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
    transactions_as_user: Transactions,
    transaction_create_expense: TransactionCreate,
    test_user: dict,
):
    """Usuário autenticado cria transação para si mesmo."""
    
    response = await transactions_as_user.create(
        payload=transaction_create_expense
    )
    
    assert response.status_code == 201
    transaction = TransactionRead.model_validate(response.json())
    assert transaction.amount == transaction_create_expense.amount
    assert transaction.user_id == test_user["id"]


@pytest.mark.auth_jwt
async def test_user_cannot_specify_different_user_id(
    transactions_as_user: Transactions,
    transaction_create_expense: TransactionCreate,
):
    """Usuário não pode criar transação para outro usuário."""
    
    transaction_create_expense.user_id = 999
    
    with pytest.raises(HTTPStatusError) as exc_info:
        await transactions_as_user.create(
            payload=transaction_create_expense
        )
    
    assert exc_info.value.response.status_code in [403, 422]


@pytest.mark.auth_jwt
async def test_create_transaction_income_with_jwt_user(
    transactions_as_user: Transactions,
    transaction_create_income: TransactionCreate,
    test_user: dict,
):
    """Usuário cria transação de receita."""
    
    response = await transactions_as_user.create(
        payload=transaction_create_income
    )
    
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
    
    invalid_data = {
        "description": "Test",
        "type": "expense",
        "category_id": expense_category,
    }
    
    with pytest.raises(HTTPStatusError) as exc_info:
        await transactions.create(payload=invalid_data)
    
    assert exc_info.value.response.status_code == 422


@pytest.mark.auth_bot
async def test_create_transaction_negative_amount(
    transactions: Transactions,
    expense_category: int,
):
    """Testa criação com valor negativo."""
    
    invalid_data = {
        "amount": -100.00,
        "description": "Test",
        "type": "expense",
        "category_id": expense_category,
        "transaction_date": datetime.now().isoformat(),
    }
    
    with pytest.raises(HTTPStatusError) as exc_info:
        await transactions.create(payload=invalid_data)
    
    response = exc_info.value.response
    assert response.status_code == 422, response.content


@pytest.mark.auth_bot
async def test_create_transaction_invalid_category(
    transactions: Transactions,
    test_user: dict,
):
    """Testa criação com categoria inexistente."""
    
    invalid_data = {
        'user_id': test_user["id"],
        "amount": 100.00,
        "description": "Test",
        "type": "expense",
        "category_id": 99999,
        "transaction_date": datetime.now().isoformat(),
    }
    
    with pytest.raises(HTTPStatusError) as exc_info:
        await transactions.create(payload=invalid_data)
    
    response = exc_info.value.response
    assert response.status_code == 404, response.content


# ============================================================================
# Testes de Listagem - Bot Secret
# ============================================================================

@pytest.mark.auth_bot
async def test_list_transactions_with_bot(
    transactions: Transactions,
    transaction_create_expense: TransactionCreate,
    test_user: dict,
):
    """Bot pode listar todas as transações."""
    
    transaction_create_expense.user_id = test_user['id']
    for i in range(3):
        await transactions.create(
            payload=transaction_create_expense
        )
    
    response = await transactions.list()
    
    assert response.status_code == 200
    data = response.json()
    assert "items" in data
    assert "total" in data
    assert len(data["items"]) >= 3


@pytest.mark.auth_bot
async def test_list_transactions_empty_bot(transactions):
    """Listagem vazia com bot secret."""
    
    response = await transactions.list()
    
    assert response.status_code == 200
    data = response.json()
    assert "items" in data
    assert isinstance(data["items"], list)


# ============================================================================
# Testes de Listagem - JWT User
# ============================================================================

@pytest.mark.auth_jwt
async def test_list_transactions_with_jwt_user(
    transactions_as_user: Transactions,
    transaction_create_expense: TransactionCreate,
    test_user: dict,
):
    """Usuário lista apenas suas transações."""
    
    for i in range(3):
        await transactions_as_user.create(
            payload=transaction_create_expense
        )
    
    response = await transactions_as_user.list()
    
    assert response.status_code == 200
    data = response.json()
    
    # Verifica que todas são do usuário
    for item in data["items"]:
        assert item["user_id"] == test_user["id"]


@pytest.mark.auth_jwt
async def test_user_only_sees_own_transactions(
    auth,
    user_create,
    transactions: Transactions,
    transactions_as_user: Transactions,
    transaction_create_expense: TransactionCreate,
    test_user: dict,
):
    """Usuário não vê transações de outros usuários."""

    other_user = (await auth.register(
        payload=user_create,
    )).json()

    await transactions_as_user.create(
        payload=transaction_create_expense,
    )

    await transactions.create(
        payload=TransactionCreate(
            user_id=other_user["id"],
            amount=200.00,
            description="Transação de outro usuário",
            type=TransactionType.EXPENSE,
            category_id=transaction_create_expense.category_id,
            transaction_date=datetime.now(),
        )
    )
    
    response = await transactions_as_user.list()
    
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
    test_user: dict,
):
    """Testa filtro por tipo."""
    
    transaction_create_expense.user_id = test_user['id']
    transaction_create_income.user_id = test_user['id']
    await transactions.create(
        payload=transaction_create_expense
    )
    await transactions.create(
        payload=transaction_create_income
    )
    
    
    response = await transactions.list(params={"transaction_type": "expense"})
    
    data = response.json()
    for item in data["items"]:
        if item.get("type"):
            assert item["type"] == "expense"


@pytest.mark.auth_jwt
async def test_list_transactions_with_date_range_user(
    transactions_as_user: Transactions,
    transaction_create_expense: TransactionCreate,
):
    """Usuário filtra por período."""
    
    today = datetime.now()
    yesterday = today - timedelta(days=1)
    
    transaction_create_expense.transaction_date = yesterday
    await transactions_as_user.create(
        payload=transaction_create_expense
    )
    
    
    response = await transactions_as_user.list(params={
        "start_date": yesterday.date().isoformat(),
        "end_date": today.date().isoformat(),
    })
    
    assert response.status_code == 200
    data = response.json()
    assert len(data["items"]) >= 1


@pytest.mark.auth_bot
async def test_list_transactions_pagination(
    transactions: Transactions,
    transaction_create_expense: TransactionCreate,
    test_user: dict,
):
    """Testa paginação."""
    
    transaction_create_expense.user_id = test_user['id']
    for i in range(25):
        await transactions.create(
            payload=transaction_create_expense
        )
    
    
    response = await transactions.list(params={"page": 1, "page_size": 10})
    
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
    test_user: dict,
):
    """Bot busca transação por ID."""
    
    transaction_create_expense.user_id = test_user['id']
    create_response = await transactions.create(
        payload=transaction_create_expense
    )
    transaction = TransactionRead.model_validate(create_response.json())
    
    response = await transactions.get_by_id(transaction_id=transaction.id)
    
    assert response.status_code == 200
    found = TransactionRead.model_validate(response.json())
    assert found.id == transaction.id
    assert found.amount == transaction.amount


@pytest.mark.auth_bot
async def test_get_transaction_not_found_bot(transactions):
    """Bot tenta buscar transação inexistente."""
    with pytest.raises(HTTPStatusError) as exc_info:
        await transactions.get_by_id(transaction_id=99999)
    
    assert exc_info.value.response.status_code == 404


# ============================================================================
# Testes de Busca por ID - JWT User
# ============================================================================

@pytest.mark.auth_jwt
async def test_get_transaction_by_id_with_jwt_user(
    transactions_as_user: Transactions,
    transaction_create_expense: TransactionCreate,
):
    """Usuário busca sua própria transação."""
    
    create_response = await transactions_as_user.create(
        payload=transaction_create_expense
    )
    transaction = TransactionRead.model_validate(create_response.json())
    
    
    response = await transactions_as_user.get_by_id(transaction_id=transaction.id)
    
    assert response.status_code == 200
    found = TransactionRead.model_validate(response.json())
    assert found.id == transaction.id


@pytest.mark.auth_jwt
async def test_user_cannot_get_other_user_transaction(
    auth,
    user_create,
    transactions: Transactions,
    transactions_as_user: Transactions,
    transaction_create_expense: TransactionCreate,
):
    """Usuário não pode buscar transação de outro usuário."""

    other_user = (await auth.register(
        payload=user_create,
    )).json()

    await transactions_as_user.create(
        payload=transaction_create_expense,
    )

    create_response = await transactions.create(
        payload=TransactionCreate(
            user_id=other_user["id"],
            amount=200.00,
            description="Transação de outro usuário",
            type=TransactionType.EXPENSE,
            category_id=transaction_create_expense.category_id,
            transaction_date=datetime.now(),
        )
    )

    other_transaction_id = create_response.json()["id"]
    
    with pytest.raises(HTTPStatusError) as exc_info:
        await transactions_as_user.get_by_id(transaction_id=other_transaction_id)
    
    assert exc_info.value.response.status_code == 404


# ============================================================================
# Testes de Atualização - Bot
# ============================================================================

@pytest.mark.auth_bot
async def test_update_transaction_with_bot(
    transactions: Transactions,
    transaction_create_expense: TransactionCreate,
    test_user: dict,
):
    """Bot atualiza transação."""
    
    transaction_create_expense.user_id = test_user['id']
    create_response = await transactions.create(
        payload=transaction_create_expense
    )
    transaction = TransactionRead.model_validate(create_response.json())
    
    update_data = TransactionUpdate(
        amount=200.00,
        description="Descrição atualizada",
    )
    response = await transactions.update(
        transaction_id=transaction.id,
        payload=update_data
    )
    
    assert response.status_code == 200
    updated = TransactionRead.model_validate(response.json())
    assert updated.amount == 200.00
    assert updated.description == "Descrição atualizada"


@pytest.mark.auth_bot
async def test_update_transaction_partial_bot(
    transactions: Transactions,
    transaction_create_expense: TransactionCreate,
    test_user: dict,
):
    """Bot faz atualização parcial."""
    
    transaction_create_expense.user_id = test_user['id']
    create_response = await transactions.create(
        payload=transaction_create_expense
    )
    transaction = TransactionRead.model_validate(create_response.json())
    original_description = transaction.description
    
    
    update_data = TransactionUpdate(amount=300.00)
    response = await transactions.update(
        transaction_id=transaction.id,
        payload=update_data
    )
    
    updated = TransactionRead.model_validate(response.json())
    assert updated.amount == 300.00
    assert updated.description == original_description


# ============================================================================
# Testes de Atualização - JWT User
# ============================================================================

@pytest.mark.auth_jwt
async def test_update_transaction_with_jwt_user(
    transactions_as_user: Transactions,
    transaction_create_expense: TransactionCreate,
):
    """Usuário atualiza sua própria transação."""
    
    create_response = await transactions_as_user.create(
        payload=transaction_create_expense
    )
    transaction = TransactionRead.model_validate(create_response.json())
    
    
    update_data = TransactionUpdate(amount=250.00)
    response = await transactions_as_user.update(
        transaction_id=transaction.id,
        payload=update_data
    )
    
    assert response.status_code == 200
    updated = TransactionRead.model_validate(response.json())
    assert updated.amount == 250.00


@pytest.mark.auth_jwt
async def test_user_cannot_update_other_user_transaction(
    auth,
    user_create,
    transactions: Transactions,
    transactions_as_user: Transactions,
    transaction_create_expense: TransactionCreate,
):
    """Usuário não pode atualizar transação de outro."""
    
    other_user = (await auth.register(
        payload=user_create,
    )).json()

    transaction_create_expense.user_id = other_user["id"]
    other_user_transaction_id = (await transactions.create(
        payload=transaction_create_expense,
    )).json()['id']

    update_data = TransactionUpdate(amount=100.00)
    with pytest.raises(HTTPStatusError) as exc_info:
        await transactions_as_user.update(
            transaction_id=other_user_transaction_id,
            payload=update_data
        )
    
    assert exc_info.value.response.status_code == 404


# ============================================================================
# Testes de Deleção - Bot
# ============================================================================

@pytest.mark.auth_bot
async def test_delete_transaction_with_bot(
    transactions: Transactions,
    transaction_create_expense: TransactionCreate,
    test_user: dict,
):
    """Bot deleta transação."""
    
    transaction_create_expense.user_id = test_user['id']
    create_response = await transactions.create(
        payload=transaction_create_expense
    )
    transaction = TransactionRead.model_validate(create_response.json())
    
    
    response = await transactions.delete(transaction_id=transaction.id)
    
    assert response.status_code == 200
    
    # Verifica que não existe mais
    with pytest.raises(HTTPStatusError) as exc_info:
        await transactions.get_by_id(transaction_id=transaction.id)
    assert exc_info.value.response.status_code == 404


@pytest.mark.auth_bot
async def test_delete_transaction_not_found_bot(transactions):
    """Bot tenta deletar transação inexistente."""
    with pytest.raises(HTTPStatusError) as exc_info:
        await transactions.delete(transaction_id=99999)
    
    assert exc_info.value.response.status_code == 404


# ============================================================================
# Testes de Deleção - JWT User
# ============================================================================

@pytest.mark.auth_jwt
async def test_delete_transaction_with_jwt_user(
    transactions_as_user: Transactions,
    transaction_create_expense: TransactionCreate,
):
    """Usuário deleta sua própria transação."""
    
    create_response = await transactions_as_user.create(
        payload=transaction_create_expense
    )
    transaction = TransactionRead.model_validate(create_response.json())
    
    
    response = await transactions_as_user.delete(transaction_id=transaction.id)
    
    assert response.status_code == 200


@pytest.mark.auth_jwt
async def test_user_cannot_delete_other_user_transaction(
    auth,
    user_create,
    transactions: Transactions,
    transactions_as_user: Transactions,
    transaction_create_expense: TransactionCreate,
):
    """Usuário não pode deletar transação de outro."""
    
    other_user = (await auth.register(
        payload=user_create,
    )).json()

    await transactions_as_user.create(
        payload=transaction_create_expense,
    )

    other_transaction_id = (await transactions.create(
        payload=TransactionCreate(
            user_id=other_user["id"],
            amount=200.00,
            description="Transação de outro usuário",
            type=TransactionType.EXPENSE,
            category_id=transaction_create_expense.category_id,
            transaction_date=datetime.now(),
        )
    )).json()['id']
    
    with pytest.raises(HTTPStatusError) as exc_info:
        await transactions_as_user.delete(transaction_id=other_transaction_id)
    
    assert exc_info.value.response.status_code in [403, 404]


# ============================================================================
# Testes de Autorização
# ============================================================================

async def test_unauthorized_without_credentials(client):
    """Requisição sem credenciais falha."""
    
    with pytest.raises(HTTPStatusError) as exc_info:
        response = await client.get('/transactions/')
        response.raise_for_status()
    
    assert exc_info.value.response.status_code == 401


async def test_both_auth_methods_create_transactions(
    transactions: Transactions,
    transactions_as_user: Transactions,
    transaction_create_expense: TransactionCreate,
    test_user: dict,
):
    """Ambos métodos de autenticação funcionam."""
    
    response_jwt = await transactions_as_user.create(
        payload=transaction_create_expense
    )
    
    assert response_jwt.status_code == 201
    assert response_jwt.json()['user_id'] == test_user['id']

    transaction_create_expense.user_id = test_user['id']
    response_bot = await transactions.create(
        payload=transaction_create_expense
    )
    
    assert response_bot.status_code == 201
    assert response_bot.json()['user_id'] == test_user['id']


# ============================================================================
# Testes de Integração (Fluxo Completo)
# ============================================================================

@pytest.mark.integration
async def test_complete_transaction_lifecycle_bot(
    transactions: Transactions,
    transaction_create_expense: TransactionCreate,
    test_user: dict,
):
    """Ciclo completo com bot: criar → buscar → atualizar → deletar."""
    # 1. Criar
    transaction_create_expense.user_id = test_user['id']
    create_response = await transactions.create(
        payload=transaction_create_expense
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
        payload=update_data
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
    transactions_as_user: Transactions,
    transaction_create_expense: TransactionCreate,
):
    """Ciclo completo com JWT user."""
    # 1. Criar
    create_response = await transactions_as_user.create(
        payload=transaction_create_expense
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
        payload=update_data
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
    (0, True),
    (-10.00, False),
])
@pytest.mark.auth_bot
async def test_create_transaction_amount_validation(
    transactions: Transactions,
    expense_category: int,
    amount: float,
    expected_valid: bool,
    test_user: dict,
):
    """Valida diferentes valores de transação."""
    
    data = {
        "user_id": test_user['id'],
        "amount": amount,
        "description": "Test",
        "type": "expense",
        "category_id": expense_category,
        "transaction_date": datetime.now().isoformat(),
    }
    
    if expected_valid:
        response = await transactions.create(payload=data)
        assert response.status_code == 201
    else:
        with pytest.raises(HTTPStatusError) as exc_info:
            await transactions.create(payload=data)
        assert exc_info.value.response.status_code == 422


@pytest.mark.parametrize("description", [
    "Compra simples",
    "A" * 255,
    "Café ☕ no centro",
    "Compra & Venda",
])
@pytest.mark.auth_bot
async def test_create_transaction_various_descriptions(
    transactions: Transactions,
    expense_category: int,
    description: str,
    test_user: dict,
):
    """Testa várias descrições."""
    
    data = {
        "user_id": test_user['id'],
        "amount": 100.00,
        "description": description,
        "type": "expense",
        "category_id": expense_category,
        "transaction_date": datetime.now().isoformat(),
    }
    
    response = await transactions.create(payload=data)
    
    assert response.status_code == 201
    transaction = TransactionRead.model_validate(response.json())
    assert transaction.description == description
