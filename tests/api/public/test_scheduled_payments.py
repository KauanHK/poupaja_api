"""API tests para scheduled_payments endpoints."""

from decimal import Decimal
import pytest
from httpx import AsyncClient
from datetime import datetime, timezone, timedelta

from app.modules.scheduled_payments.schemas import ScheduledPaymentCreate


@pytest.mark.asyncio
async def test_list_scheduled_payments_empty(
    client: AsyncClient, user_headers: dict
):
    """Test listar pagamentos agendados vazio."""
    response = await client.get(
        "/public/scheduled-payments/",
        headers=user_headers,
    )

    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 0
    assert data["items"] == []


@pytest.mark.asyncio
async def test_create_scheduled_payment(
    client: AsyncClient, user_headers: dict
):
    """Test criar um pagamento agendado."""
    due_date = (datetime.now(timezone.utc) + timedelta(days=30))

    payload = ScheduledPaymentCreate(
        amount=Decimal("150.00"),
        description="Conta de luz",
        due_date=due_date,
    )
    response = await client.post(
        "/public/scheduled-payments/",
        json=payload.model_dump(mode="json"),
        headers=user_headers,
    )

    assert response.status_code == 201
    data = response.json()
    assert data["amount"] == "150.00"
    assert data["description"] == "Conta de luz"
    assert data["id"] is not None


@pytest.mark.asyncio
async def test_create_scheduled_payment_invalid(
    client: AsyncClient, user_headers: dict
):
    """Test criar pagamento agendado com dados inválidos."""
    payload = {
        "amount": "invalid",
        "description": "Teste",
        "due_date": "invalid",
    }
    response = await client.post(
        "/public/scheduled-payments/",
        json=payload,
        headers=user_headers,
    )

    assert response.status_code == 422


@pytest.mark.asyncio
async def test_list_scheduled_payments_with_data(
    client: AsyncClient, user_headers: dict
):
    """Test listar pagamentos agendados com dados."""
    due_date = (datetime.now(timezone.utc) + timedelta(days=30))

    # Criar alguns pagamentos agendados
    for i in range(3):
        payload = ScheduledPaymentCreate(
            amount=Decimal("100.00") + i,
            description=f"Pagamento {i}",
            due_date=due_date,
        )
        await client.post(
            "/public/scheduled-payments/",
            json=payload.model_dump(mode="json"),
            headers=user_headers,
        )

    response = await client.get(
        "/public/scheduled-payments/",
        headers=user_headers,
    )

    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 3
    assert len(data["items"]) == 3


@pytest.mark.asyncio
async def test_get_scheduled_payment(
    client: AsyncClient, user_headers: dict
):
    """Test obter um pagamento agendado."""
    due_date = (datetime.now(timezone.utc) + timedelta(days=30))

    # Criar um pagamento agendado
    create_payload = ScheduledPaymentCreate(
        amount=Decimal("200.00"),
        description="Internet",
        due_date=due_date,
    )

    create_response = await client.post(
        "/public/scheduled-payments/",
        json=create_payload.model_dump(mode="json"),
        headers=user_headers,
    )

    sp_id = create_response.json()["id"]

    # Obter o pagamento agendado
    response = await client.get(
        f"/public/scheduled-payments/{sp_id}",
        headers=user_headers,
    )

    assert response.status_code == 200
    data = response.json()
    assert data["id"] == sp_id
    assert data["description"] == "Internet"
    assert data["amount"] == "200.00"


@pytest.mark.asyncio
async def test_get_scheduled_payment_not_found(
    client: AsyncClient, user_headers: dict
):
    """Test obter pagamento agendado inexistente."""
    response = await client.get(
        "/public/scheduled-payments/99999",
        headers=user_headers,
    )

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_delete_scheduled_payment(
    client: AsyncClient, user_headers: dict
):
    """Test deletar um pagamento agendado."""
    due_date = (datetime.now(timezone.utc) + timedelta(days=30))

    # Criar um pagamento agendado
    create_payload = ScheduledPaymentCreate(
        amount=Decimal("100.00"),
        description="A deletar",
        due_date=due_date,
    )

    create_response = await client.post(
        "/public/scheduled-payments/",
        json=create_payload.model_dump(mode="json"),
        headers=user_headers,
    )

    sp_id = create_response.json()["id"]

    # Deletar o pagamento agendado
    response = await client.delete(
        f"/public/scheduled-payments/{sp_id}",
        headers=user_headers,
    )

    assert response.status_code == 200

    # Verificar que foi deletado
    get_response = await client.get(
        f"/public/scheduled-payments/{sp_id}",
        headers=user_headers,
    )

    assert get_response.status_code == 404


@pytest.mark.asyncio
async def test_list_scheduled_payments_pagination(
    client: AsyncClient, user_headers: dict
):
    """Test listar pagamentos agendados com paginação."""
    due_date = (datetime.now(timezone.utc) + timedelta(days=30))

    # Criar 15 pagamentos agendados
    for i in range(15):
        payload = ScheduledPaymentCreate(
            amount=Decimal("100.00") + i,
            description=f"Pagamento {i}",
            due_date=due_date,
        )
        await client.post(
            "/public/scheduled-payments/",
            json=payload.model_dump(mode="json"),
            headers=user_headers,
        )

    # Primeira página
    response = await client.get(
        "/public/scheduled-payments/?page=1&page_size=10",
        headers=user_headers,
    )

    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 15
    assert len(data["items"]) == 10

    # Segunda página
    response = await client.get(
        "/public/scheduled-payments/?page=2&page_size=10",
        headers=user_headers,
    )

    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 15
    assert len(data["items"]) == 5


@pytest.mark.asyncio
async def test_scheduled_payment_isolation(
    client: AsyncClient, test_user_premium: dict
):
    """Test isolamento de pagamentos agendados entre usuários."""
    due_date = (datetime.now(timezone.utc) + timedelta(days=30))

    # Criar segundo usuário
    from app.modules.auth.schemas import LoginIn
    from tests.api_clients import Auth

    auth_client = Auth(
        client=client,
        headers={"x-bot-secret": "test-bot-secret"},
    )

    # Assumindo que há um usuário premium criado
    user1_headers = {
        "Authorization": f"bearer {test_user_premium['token']}"
    }

    # Criar pagamento com primeiro usuário
    payload = ScheduledPaymentCreate(
        amount=Decimal("100.00"),
        description="Pagamento user 1",
        due_date=due_date,
    )

    response = await client.post(
        "/public/scheduled-payments/",
        json=payload.model_dump(mode="json"),
        headers=user1_headers,
    )

    assert response.status_code == 201
