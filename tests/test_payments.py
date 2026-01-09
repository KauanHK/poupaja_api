"""Testes completos para endpoints de pagamentos."""

from datetime import datetime, timedelta
from decimal import Decimal
import pytest
from httpx import HTTPStatusError
from faker import Faker

from app.schemas.payments import (
    PaymentCreate,
    PaymentRead,
    PaymentUpdate,
)
from app.models.cakto.payments import PaymentStatus

from tests.api_clients.payments import Payments

fake = Faker("pt_BR")


# ============================================================================
# Fixtures de Pagamentos
# ============================================================================


@pytest.fixture
def payment_create(test_user: dict) -> PaymentCreate:
    """Dados válidos para criar pagamento."""
    return PaymentCreate(
        user_id=test_user["id"],
        amount=Decimal("99.90"),
        status=PaymentStatus.PIX_GERADO.value,
        pix_qr_code="00020126580014br.gov.bcb.pix0136a1234567-89ab-cdef-0123-456789abcdef5204000053039865802BR5913Exemplo Corp6008BRASILIA62070503***63041D3D",
        expires_at=datetime.now() + timedelta(hours=24),
    )


@pytest.fixture
def payment_create_approved(test_user: dict) -> PaymentCreate:
    """Dados válidos para criar pagamento já aprovado."""
    return PaymentCreate(
        user_id=test_user["id"],
        amount=Decimal("199.90"),
        status=PaymentStatus.PURCHASE_APPROVED.value,
        pix_qr_code="00020126580014br.gov.bcb.pix0136b2345678-90ab-cdef-0123-456789abcdef5204000053039865802BR5913Exemplo Corp6008BRASILIA62070503***63041D3D",
        expires_at=datetime.now() + timedelta(hours=24),
    )


# ============================================================================
# Testes de Criação - Bot Secret
# ============================================================================


@pytest.mark.auth_bot
async def test_create_payment_with_bot(
    payments: Payments,
    payment_create: PaymentCreate,
):
    """Testa criação de pagamento usando bot secret."""

    response = await payments.create(payload=payment_create)

    assert response.status_code == 201
    payment = PaymentRead.model_validate(response.json())
    assert payment.amount == payment_create.amount
    assert payment.status == payment_create.status
    assert payment.user_id == payment_create.user_id
    assert payment.pix_qr_code == payment_create.pix_qr_code
    assert payment.id > 0


@pytest.mark.auth_bot
async def test_create_payment_approved_with_bot(
    payments: Payments,
    payment_create_approved: PaymentCreate,
):
    """Testa criação de pagamento aprovado usando bot secret."""

    response = await payments.create(payload=payment_create_approved)

    assert response.status_code == 201
    payment = PaymentRead.model_validate(response.json())
    assert payment.amount == payment_create_approved.amount
    assert payment.status == PaymentStatus.PURCHASE_APPROVED.value
    assert payment.user_id == payment_create_approved.user_id


# ============================================================================
# Testes de Leitura - Bot Secret
# ============================================================================


@pytest.mark.auth_bot
async def test_get_payment_by_id_with_bot(
    payments: Payments,
    payment_create: PaymentCreate,
):
    """Testa busca de pagamento por ID usando bot secret."""

    # Cria pagamento
    create_response = await payments.create(payload=payment_create)
    payment_id = create_response.json()["id"]

    # Busca por ID
    response = await payments.get_by_id(payment_id=payment_id)

    assert response.status_code == 200
    payment = PaymentRead.model_validate(response.json())
    assert payment.id == payment_id
    assert payment.amount == payment_create.amount


@pytest.mark.auth_bot
async def test_get_payment_not_found(payments: Payments):
    """Testa busca de pagamento inexistente."""

    with pytest.raises(HTTPStatusError) as exc_info:
        await payments.get_by_id(payment_id=999999)

    assert exc_info.value.response.status_code == 404


@pytest.mark.auth_bot
async def test_list_payments_with_bot(
    payments: Payments,
    payment_create: PaymentCreate,
):
    """Testa listagem de pagamentos com paginação."""

    # Cria alguns pagamentos
    await payments.create(payload=payment_create)
    await payments.create(payload=payment_create)

    # Lista pagamentos
    response = await payments.list(params={"page": 1, "page_size": 10})

    assert response.status_code == 200
    data = response.json()
    assert "items" in data
    assert "total" in data
    assert "page" in data
    assert "page_size" in data
    assert len(data["items"]) >= 2


@pytest.mark.auth_bot
async def test_list_payments_filtered_by_user(
    payments: Payments,
    payment_create: PaymentCreate,
    test_user: dict,
):
    """Testa listagem de pagamentos filtrada por usuário."""

    # Cria pagamentos
    await payments.create(payload=payment_create)
    await payments.create(payload=payment_create)

    # Lista com filtro de usuário
    response = await payments.list(params={"user_id": test_user["id"]})

    assert response.status_code == 200
    data = response.json()
    assert len(data["items"]) >= 2
    for item in data["items"]:
        assert item["user_id"] == test_user["id"]


@pytest.mark.auth_bot
async def test_list_payments_filtered_by_status(
    payments: Payments,
    payment_create: PaymentCreate,
):
    """Testa listagem de pagamentos filtrada por status."""

    # Cria pagamentos
    await payments.create(payload=payment_create)

    # Lista com filtro de status
    response = await payments.list(params={"status": PaymentStatus.PIX_GERADO.value})

    assert response.status_code == 200
    data = response.json()
    for item in data["items"]:
        assert item["status"] == PaymentStatus.PIX_GERADO.value


# ============================================================================
# Testes de Atualização - Bot Secret
# ============================================================================


@pytest.mark.auth_bot
async def test_update_payment_status_with_bot(
    payments: Payments,
    payment_create: PaymentCreate,
):
    """Testa atualização de status de pagamento."""

    # Cria pagamento
    create_response = await payments.create(payload=payment_create)
    payment_id = create_response.json()["id"]

    # Atualiza status
    update_data = PaymentUpdate(
        status=PaymentStatus.PURCHASE_APPROVED.value,
        paid_at=datetime.now(),
    )
    response = await payments.update(payment_id=payment_id, payload=update_data)

    assert response.status_code == 200
    payment = PaymentRead.model_validate(response.json())
    assert payment.status == PaymentStatus.PURCHASE_APPROVED.value
    assert payment.paid_at is not None


@pytest.mark.auth_bot
async def test_update_payment_to_refunded_with_bot(
    payments: Payments,
    payment_create: PaymentCreate,
):
    """Testa atualização de pagamento para reembolsado."""

    # Cria pagamento
    create_response = await payments.create(payload=payment_create)
    payment_id = create_response.json()["id"]

    # Atualiza para reembolsado
    update_data = PaymentUpdate(
        status=PaymentStatus.REFUNDED.value,
        refunded_at=datetime.now(),
    )
    response = await payments.update(payment_id=payment_id, payload=update_data)

    assert response.status_code == 200
    payment = PaymentRead.model_validate(response.json())
    assert payment.status == PaymentStatus.REFUNDED.value
    assert payment.refunded_at is not None


@pytest.mark.auth_bot
async def test_update_payment_approved_without_paid_at_fails(
    payments: Payments,
    payment_create: PaymentCreate,
):
    """Testa que não é possível marcar como aprovado sem paid_at."""

    # Cria pagamento
    create_response = await payments.create(payload=payment_create)
    payment_id = create_response.json()["id"]

    # Tenta atualizar sem paid_at
    update_data = PaymentUpdate(status=PaymentStatus.PURCHASE_APPROVED.value)

    with pytest.raises(HTTPStatusError) as exc_info:
        await payments.update(payment_id=payment_id, payload=update_data)

    assert exc_info.value.response.status_code in [400, 422]


@pytest.mark.auth_bot
async def test_update_payment_refunded_without_refunded_at_fails(
    payments: Payments,
    payment_create: PaymentCreate,
):
    """Testa que não é possível marcar como reembolsado sem refunded_at."""

    # Cria pagamento
    create_response = await payments.create(payload=payment_create)
    payment_id = create_response.json()["id"]

    # Tenta atualizar sem refunded_at
    update_data = PaymentUpdate(status=PaymentStatus.REFUNDED.value)

    with pytest.raises(HTTPStatusError) as exc_info:
        await payments.update(payment_id=payment_id, payload=update_data)

    assert exc_info.value.response.status_code in [400, 422]


# ============================================================================
# Testes de Deleção - Bot Secret
# ============================================================================


@pytest.mark.auth_bot
async def test_delete_payment_with_bot(
    payments: Payments,
    payment_create: PaymentCreate,
):
    """Testa deleção de pagamento."""

    # Cria pagamento
    create_response = await payments.create(payload=payment_create)
    payment_id = create_response.json()["id"]

    # Deleta pagamento
    response = await payments.delete(payment_id=payment_id)

    assert response.status_code == 200

    # Verifica que não existe mais
    with pytest.raises(HTTPStatusError) as exc_info:
        await payments.get_by_id(payment_id=payment_id)

    assert exc_info.value.response.status_code == 404


# ============================================================================
# Testes de Autenticação JWT - Usuário
# ============================================================================


@pytest.mark.auth_jwt
async def test_list_payments_with_user_token(
    payments_as_user: Payments,
    payment_create: PaymentCreate,
    payments: Payments,
):
    """Testa listagem de pagamentos com token de usuário."""

    # Cria pagamentos com bot
    await payments.create(payload=payment_create)

    # Lista com token de usuário
    response = await payments_as_user.list()

    assert response.status_code == 200
    data = response.json()
    assert "items" in data


@pytest.mark.auth_jwt
async def test_get_payment_by_id_with_user_token(
    payments_as_user: Payments,
    payment_create: PaymentCreate,
    payments: Payments,
):
    """Testa busca de pagamento por ID com token de usuário."""

    # Cria pagamento com bot
    create_response = await payments.create(payload=payment_create)
    payment_id = create_response.json()["id"]

    # Busca com token de usuário
    response = await payments_as_user.get_by_id(payment_id=payment_id)

    assert response.status_code == 200
    payment = PaymentRead.model_validate(response.json())
    assert payment.id == payment_id


@pytest.mark.auth_jwt
async def test_create_payment_with_user_token_forbidden(
    payments_as_user: Payments,
    payment_create: PaymentCreate,
):
    """Testa que usuário comum não pode criar pagamento."""

    with pytest.raises(HTTPStatusError) as exc_info:
        await payments_as_user.create(payload=payment_create)

    assert exc_info.value.response.status_code == 403


@pytest.mark.auth_jwt
async def test_update_payment_with_user_token_forbidden(
    payments_as_user: Payments,
    payment_create: PaymentCreate,
    payments: Payments,
):
    """Testa que usuário comum não pode atualizar pagamento."""

    # Cria pagamento com bot
    create_response = await payments.create(payload=payment_create)
    payment_id = create_response.json()["id"]

    # Tenta atualizar com token de usuário
    update_data = PaymentUpdate(status=PaymentStatus.PURCHASE_APPROVED.value)

    with pytest.raises(HTTPStatusError) as exc_info:
        await payments_as_user.update(payment_id=payment_id, payload=update_data)

    assert exc_info.value.response.status_code == 403


@pytest.mark.auth_jwt
async def test_delete_payment_with_user_token_forbidden(
    payments_as_user: Payments,
    payment_create: PaymentCreate,
    payments: Payments,
):
    """Testa que usuário comum não pode deletar pagamento."""

    # Cria pagamento com bot
    create_response = await payments.create(payload=payment_create)
    payment_id = create_response.json()["id"]

    # Tenta deletar com token de usuário
    with pytest.raises(HTTPStatusError) as exc_info:
        await payments_as_user.delete(payment_id=payment_id)

    assert exc_info.value.response.status_code == 403
