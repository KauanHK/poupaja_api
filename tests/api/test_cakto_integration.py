"""Testes completos para integração com Cakto."""

from datetime import datetime, timedelta
from decimal import Decimal

import pytest
from faker import Faker
from unittest.mock import AsyncMock, Mock, patch

from app.integrations.cakto.webhook.service import WebhookEventService
from app.integrations.cakto.pix_gerado.service import PixGeradoService
from app.integrations.cakto.purchase_approved.service import PurchaseApprovedService
from app.integrations.cakto.refund.service import RefundService
from app.modules.cakto.webhook_event.schemas import (
    CaktoWebhookPayload,
    CaktoWebhookData,
    CaktoCustomerData,
    CaktoProductData,
    CaktoOfferData,
    CaktoCommissionData,
    CaktoPixData,
)
from app.modules.cakto.webhook_event.model import WebhookEvent
from app.modules.users.model import User
from app.modules.users.schemas import UserCreate
from app.core.config import settings
from app.core.exceptions import NotFound, ForbiddenAction

fake = Faker("pt_BR")


# ============================================================================
# Fixtures
# ============================================================================


@pytest.fixture
def cakto_customer_data() -> CaktoCustomerData:
    """Dados de cliente da Cakto."""
    return CaktoCustomerData(
        name=fake.name(),
        email=fake.email(),
        birthDate=datetime.now() - timedelta(days=365 * 25),
        phone=fake.cellphone_number()[4:],
        docType="cpf",
        docNumber="".join([str(fake.random_digit()) for _ in range(11)]),
    )


@pytest.fixture
def cakto_product_data_premium_mensal() -> CaktoProductData:
    """Dados de produto premium mensal da Cakto."""
    return CaktoProductData(
        id="prod_123",
        name="Poupa Já - Assistente Financeiro - Mensal - Premium",
        short_id="PJ_PREMIUM_M",
        supportEmail="support@poupaja.com",
        type="digital",
        invoiceDescription="Assinatura Premium Mensal",
    )


@pytest.fixture
def cakto_product_data_premium_anual() -> CaktoProductData:
    """Dados de produto premium anual da Cakto."""
    return CaktoProductData(
        id="prod_456",
        name="Poupa Já -  Assistente Financeiro -  Anual - Premium",
        short_id="PJ_PREMIUM_A",
        supportEmail="support@poupaja.com",
        type="digital",
        invoiceDescription="Assinatura Premium Anual",
    )


@pytest.fixture
def cakto_product_data_basico_mensal() -> CaktoProductData:
    """Dados de produto básico mensal da Cakto."""
    return CaktoProductData(
        id="prod_789",
        name="Poupa Já - Assistente Financeiro - Mensal - Básico",
        short_id="PJ_BASIC_M",
        supportEmail="support@poupaja.com",
        type="digital",
        invoiceDescription="Assinatura Básica Mensal",
    )


@pytest.fixture
def cakto_offer_data() -> CaktoOfferData:
    """Dados de oferta da Cakto."""
    return CaktoOfferData(
        id="offer_123",
        image="https://example.com/image.png",
        name="Oferta Premium",
        price=Decimal("49.90"),
    )


@pytest.fixture
def cakto_commission_data() -> CaktoCommissionData:
    """Dados de comissão da Cakto."""
    return CaktoCommissionData(
        user="affiliate_123",
        totalAmount=Decimal("5.00"),
        percentage=Decimal("10.0"),
        type="affiliate",
    )


@pytest.fixture
def cakto_pix_data() -> CaktoPixData:
    """Dados de PIX da Cakto."""
    return CaktoPixData(
        qrCode="00020126580014BR.GOV.BCB.PIX...",
        user_journey="pix_copy_paste",
        expirationDate=datetime.now() + timedelta(hours=24),
    )


@pytest.fixture
def cakto_webhook_data(
    cakto_customer_data: CaktoCustomerData,
    cakto_product_data_premium_mensal: CaktoProductData,
    cakto_offer_data: CaktoOfferData,
    cakto_commission_data: CaktoCommissionData,
    cakto_pix_data: CaktoPixData,
) -> CaktoWebhookData:
    """Dados completos do webhook da Cakto."""
    return CaktoWebhookData(
        id="order_123456",
        refId="ref_123",
        customer=cakto_customer_data,
        address=None,
        shipping=None,
        affiliate="affiliate_123",
        offer=cakto_offer_data,
        offer_type="one_time",
        product=cakto_product_data_premium_mensal,
        checkout=1,
        parent_order="",
        subscription=None,
        subscription_period=None,
        checkoutUrl="https://checkout.cakto.com/123",
        status="pending",
        baseAmount=Decimal("49.90"),
        discount=None,
        amount=Decimal("49.90"),
        commissions=[cakto_commission_data],
        fees=Decimal("2.50"),
        couponCode=None,
        reason=None,
        refund_reason=None,
        paymentMethod="pix",
        paymentMethodName="PIX",
        installments=1,
        utm_source=None,
        utm_medium=None,
        utm_campaign=None,
        utm_term=None,
        utm_content=None,
        sck=None,
        fbc=None,
        fbp=None,
        createdAt=datetime.now(),
        due_date=None,
        paidAt=None,
        refundedAt=None,
        chargedbackAt=None,
        canceledAt=None,
        pix=cakto_pix_data,
    )


@pytest.fixture
def cakto_webhook_payload_pix_gerado(
    cakto_webhook_data: CaktoWebhookData,
) -> CaktoWebhookPayload:
    """Payload de webhook PIX gerado."""
    return CaktoWebhookPayload(
        secret=settings.CAKTO_WEBHOOK_SECRET,
        event="pix_gerado",
        data=cakto_webhook_data,
    )


@pytest.fixture
def cakto_webhook_payload_purchase_approved(
    cakto_webhook_data: CaktoWebhookData,
) -> CaktoWebhookPayload:
    """Payload de webhook compra aprovada."""
    cakto_webhook_data.status = "approved"
    cakto_webhook_data.paidAt = datetime.now()
    return CaktoWebhookPayload(
        secret=settings.CAKTO_WEBHOOK_SECRET,
        event="purchase_approved",
        data=cakto_webhook_data,
    )


@pytest.fixture
def cakto_webhook_payload_refund(
    cakto_webhook_data: CaktoWebhookData,
) -> CaktoWebhookPayload:
    """Payload de webhook reembolso."""
    cakto_webhook_data.status = "refunded"
    cakto_webhook_data.refundedAt = datetime.now()
    cakto_webhook_data.refund_reason = "Cliente solicitou cancelamento"
    return CaktoWebhookPayload(
        secret=settings.CAKTO_WEBHOOK_SECRET,
        event="refund",
        data=cakto_webhook_data,
    )


# ============================================================================
# Testes - PixGeradoService
# ============================================================================


@pytest.mark.asyncio
async def test_pix_gerado_service_creates_status_history(
    cakto_webhook_data: CaktoWebhookData,
):
    """Testa que PixGeradoService cria histórico de status."""
    # Arrange
    auth_service = AsyncMock()
    user_service = AsyncMock()
    status_history_service = AsyncMock()

    service = PixGeradoService(
        auth_service=auth_service,
        user_service=user_service,
        status_history_service=status_history_service,
    )

    # Act
    await service.process(data=cakto_webhook_data)

    # Assert
    status_history_service.create.assert_called_once()
    call_args = status_history_service.create.call_args[1]["data"]
    assert call_args.order_id == cakto_webhook_data.id
    assert call_args.old_status is None
    assert call_args.new_status == cakto_webhook_data.status


# ============================================================================
# Testes - PurchaseApprovedService
# ============================================================================


@pytest.mark.asyncio
async def test_purchase_approved_service_activates_user_premium_mensal(
    cakto_webhook_data: CaktoWebhookData,
    cakto_product_data_premium_mensal: CaktoProductData,
):
    """Testa que PurchaseApprovedService ativa usuário com produto premium mensal."""
    # Arrange
    auth_service = AsyncMock()
    user_service = AsyncMock()
    status_history_service = AsyncMock()

    mock_user = Mock(spec=User)
    mock_user.id = 1
    mock_user.email = cakto_webhook_data.customer.email
    user_service.find.return_value = mock_user

    cakto_webhook_data.product = cakto_product_data_premium_mensal
    cakto_webhook_data.status = "approved"

    service = PurchaseApprovedService(
        auth_service=auth_service,
        user_service=user_service,
        status_history_service=status_history_service,
    )

    # Act
    await service.process(data=cakto_webhook_data)

    # Assert
    user_service.find.assert_called_once_with(email=cakto_webhook_data.customer.email)
    user_service.activate.assert_called_once()

    # Verificar que a expiração é de 30 dias
    call_args = user_service.activate.call_args
    assert call_args[1]["user"] == mock_user
    expiration = call_args[1]["expiration"]
    expected_expiration = datetime.now() + timedelta(days=30)
    assert abs((expiration - expected_expiration).total_seconds()) < 5

    status_history_service.create.assert_called_once()


@pytest.mark.asyncio
async def test_purchase_approved_service_activates_user_premium_anual(
    cakto_webhook_data: CaktoWebhookData,
    cakto_product_data_premium_anual: CaktoProductData,
):
    """Testa que PurchaseApprovedService ativa usuário com produto premium anual."""
    # Arrange
    auth_service = AsyncMock()
    user_service = AsyncMock()
    status_history_service = AsyncMock()

    mock_user = Mock(spec=User)
    mock_user.id = 1
    mock_user.email = cakto_webhook_data.customer.email
    user_service.find.return_value = mock_user

    cakto_webhook_data.product = cakto_product_data_premium_anual
    cakto_webhook_data.status = "approved"

    service = PurchaseApprovedService(
        auth_service=auth_service,
        user_service=user_service,
        status_history_service=status_history_service,
    )

    # Act
    await service.process(data=cakto_webhook_data)

    # Assert
    user_service.find.assert_called_once_with(email=cakto_webhook_data.customer.email)
    user_service.activate.assert_called_once()

    # Verificar que a expiração é de 365 dias
    call_args = user_service.activate.call_args
    expiration = call_args[1]["expiration"]
    expected_expiration = datetime.now() + timedelta(days=365)
    assert abs((expiration - expected_expiration).total_seconds()) < 5

    status_history_service.create.assert_called_once()


@pytest.mark.asyncio
async def test_purchase_approved_service_activates_user_basico(
    cakto_webhook_data: CaktoWebhookData,
    cakto_product_data_basico_mensal: CaktoProductData,
):
    """Testa que PurchaseApprovedService ativa usuário com produto básico."""
    # Arrange
    auth_service = AsyncMock()
    user_service = AsyncMock()
    status_history_service = AsyncMock()

    mock_user = Mock(spec=User)
    mock_user.id = 1
    mock_user.email = cakto_webhook_data.customer.email
    user_service.find.return_value = mock_user

    cakto_webhook_data.product = cakto_product_data_basico_mensal
    cakto_webhook_data.status = "approved"

    service = PurchaseApprovedService(
        auth_service=auth_service,
        user_service=user_service,
        status_history_service=status_history_service,
    )

    # Act
    await service.process(data=cakto_webhook_data)

    # Assert
    user_service.find.assert_called_once_with(email=cakto_webhook_data.customer.email)
    user_service.activate.assert_called_once()

    # Verificar que a expiração é de 30 dias
    call_args = user_service.activate.call_args
    expiration = call_args[1]["expiration"]
    expected_expiration = datetime.now() + timedelta(days=30)
    assert abs((expiration - expected_expiration).total_seconds()) < 5


@pytest.mark.asyncio
async def test_purchase_approved_service_unknown_product_raises_error(
    cakto_webhook_data: CaktoWebhookData,
):
    """Testa que PurchaseApprovedService levanta erro para produto desconhecido."""
    # Arrange
    auth_service = AsyncMock()
    user_service = AsyncMock()
    status_history_service = AsyncMock()

    mock_user = Mock(spec=User)
    mock_user.id = 1
    user_service.find.return_value = mock_user

    # Produto desconhecido
    cakto_webhook_data.product.name = "Produto Desconhecido"

    service = PurchaseApprovedService(
        auth_service=auth_service,
        user_service=user_service,
        status_history_service=status_history_service,
    )

    # Act & Assert
    with pytest.raises(NotFound) as exc_info:
        await service.process(data=cakto_webhook_data)

    assert "Produto desconhecido" in str(exc_info.value)


# ============================================================================
# Testes - RefundService
# ============================================================================


@pytest.mark.asyncio
async def test_refund_service_deactivates_user(
    cakto_webhook_data: CaktoWebhookData,
):
    """Testa que RefundService desativa usuário."""
    # Arrange
    auth_service = AsyncMock()
    user_service = AsyncMock()
    status_history_service = AsyncMock()

    mock_user = Mock(spec=User)
    mock_user.id = 1
    mock_user.email = cakto_webhook_data.customer.email
    user_service.find.return_value = mock_user

    cakto_webhook_data.status = "refunded"
    cakto_webhook_data.refund_reason = "Cliente solicitou"

    service = RefundService(
        auth_service=auth_service,
        user_service=user_service,
        status_history_service=status_history_service,
    )

    # Act
    await service.process(data=cakto_webhook_data)

    # Assert
    user_service.find.assert_called_once_with(email=cakto_webhook_data.customer.email)
    user_service.deactivate.assert_called_once_with(user=mock_user)
    status_history_service.create.assert_called_once()


# ============================================================================
# Testes - WebhookEventService - Validação
# ============================================================================


@pytest.mark.asyncio
async def test_webhook_service_validates_secret_correctly():
    """Testa que WebhookEventService valida secret corretamente."""
    # Arrange
    repo = AsyncMock()
    auth_service = AsyncMock()
    status_history_service = AsyncMock()
    user_service = AsyncMock()
    pix_gerado_service = AsyncMock()
    purchase_approved_service = AsyncMock()
    refund_service = AsyncMock()

    service = WebhookEventService(
        repo=repo,
        auth_service=auth_service,
        status_history_service=status_history_service,
        user_service=user_service,
        pix_gerado_service=pix_gerado_service,
        purchase_approved_service=purchase_approved_service,
        refund_service=refund_service,
    )

    # Act & Assert - secret correto
    assert service._validate_secret(settings.CAKTO_WEBHOOK_SECRET) is True

    # Act & Assert - secret incorreto
    assert service._validate_secret("wrong_secret") is False


@pytest.mark.asyncio
async def test_webhook_service_rejects_invalid_secret(
    cakto_webhook_payload_pix_gerado: CaktoWebhookPayload,
):
    """Testa que WebhookEventService rejeita secret inválido."""
    # Arrange
    repo = AsyncMock()
    auth_service = AsyncMock()
    status_history_service = AsyncMock()
    user_service = AsyncMock()
    pix_gerado_service = AsyncMock()
    purchase_approved_service = AsyncMock()
    refund_service = AsyncMock()

    service = WebhookEventService(
        repo=repo,
        auth_service=auth_service,
        status_history_service=status_history_service,
        user_service=user_service,
        pix_gerado_service=pix_gerado_service,
        purchase_approved_service=purchase_approved_service,
        refund_service=refund_service,
    )

    # Modificar secret para inválido
    cakto_webhook_payload_pix_gerado.secret = "wrong_secret"

    # Act & Assert
    with pytest.raises(ForbiddenAction) as exc_info:
        await service.process(payload=cakto_webhook_payload_pix_gerado)

    assert "Invalid webhook secret" in str(exc_info.value)


@pytest.mark.asyncio
async def test_webhook_service_generates_idempotency_key_consistently():
    """Testa que a chave de idempotência é gerada de forma consistente."""
    # Arrange
    repo = AsyncMock()
    auth_service = AsyncMock()
    status_history_service = AsyncMock()
    user_service = AsyncMock()
    pix_gerado_service = AsyncMock()
    purchase_approved_service = AsyncMock()
    refund_service = AsyncMock()

    service = WebhookEventService(
        repo=repo,
        auth_service=auth_service,
        status_history_service=status_history_service,
        user_service=user_service,
        pix_gerado_service=pix_gerado_service,
        purchase_approved_service=purchase_approved_service,
        refund_service=refund_service,
    )

    order_id = "order_123"
    event_type = "pix_gerado"
    timestamp = datetime.now()

    # Act
    key1 = service._generate_idempotency_key(order_id, event_type, timestamp)
    key2 = service._generate_idempotency_key(order_id, event_type, timestamp)

    # Assert
    assert key1 == key2
    assert len(key1) == 64  # SHA256 hash length


# ============================================================================
# Testes - WebhookEventService - Processamento
# ============================================================================


@pytest.mark.asyncio
async def test_webhook_service_processes_pix_gerado_event(
    cakto_webhook_payload_pix_gerado: CaktoWebhookPayload,
):
    """Testa que WebhookEventService processa evento pix_gerado."""
    # Arrange
    repo = AsyncMock()
    auth_service = AsyncMock()
    status_history_service = AsyncMock()
    user_service = AsyncMock()
    pix_gerado_service = AsyncMock()
    purchase_approved_service = AsyncMock()
    refund_service = AsyncMock()

    # Simular que webhook não existe ainda
    repo.get_by_idempotency_key.side_effect = NotFound("Not found")

    # Simular criação de webhook
    mock_webhook = Mock(spec=WebhookEvent)
    mock_webhook.id = 1
    mock_webhook.external_order_id = "order_123"
    repo.create.return_value = mock_webhook

    # Simular que usuário já existe
    mock_user = Mock(spec=User)
    mock_user.email = cakto_webhook_payload_pix_gerado.data.customer.email
    user_service.find.return_value = mock_user

    service = WebhookEventService(
        repo=repo,
        auth_service=auth_service,
        status_history_service=status_history_service,
        user_service=user_service,
        pix_gerado_service=pix_gerado_service,
        purchase_approved_service=purchase_approved_service,
        refund_service=refund_service,
    )

    # Act
    response = await service.process(payload=cakto_webhook_payload_pix_gerado)

    # Assert
    assert response.success is True
    assert response.event_id == mock_webhook.id
    assert response.order_id == mock_webhook.external_order_id

    repo.create.assert_called_once()
    pix_gerado_service.process.assert_called_once()
    repo.mark_processed.assert_called_once()
    repo.db.commit.assert_called_once()


@pytest.mark.asyncio
async def test_webhook_service_processes_purchase_approved_event(
    cakto_webhook_payload_purchase_approved: CaktoWebhookPayload,
):
    """Testa que WebhookEventService processa evento purchase_approved."""
    # Arrange
    repo = AsyncMock()
    auth_service = AsyncMock()
    status_history_service = AsyncMock()
    user_service = AsyncMock()
    pix_gerado_service = AsyncMock()
    purchase_approved_service = AsyncMock()
    refund_service = AsyncMock()

    # Simular que webhook não existe ainda
    repo.get_by_idempotency_key.side_effect = NotFound("Not found")

    # Simular criação de webhook
    mock_webhook = Mock(spec=WebhookEvent)
    mock_webhook.id = 2
    mock_webhook.external_order_id = "order_123"
    repo.create.return_value = mock_webhook

    # Simular que usuário já existe
    mock_user = Mock(spec=User)
    mock_user.email = cakto_webhook_payload_purchase_approved.data.customer.email
    user_service.find.return_value = mock_user

    service = WebhookEventService(
        repo=repo,
        auth_service=auth_service,
        status_history_service=status_history_service,
        user_service=user_service,
        pix_gerado_service=pix_gerado_service,
        purchase_approved_service=purchase_approved_service,
        refund_service=refund_service,
    )

    # Act
    response = await service.process(payload=cakto_webhook_payload_purchase_approved)

    # Assert
    assert response.success is True
    assert response.event_id == mock_webhook.id

    repo.create.assert_called_once()
    purchase_approved_service.process.assert_called_once()
    repo.mark_processed.assert_called_once()


@pytest.mark.asyncio
async def test_webhook_service_processes_refund_event(
    cakto_webhook_payload_refund: CaktoWebhookPayload,
):
    """Testa que WebhookEventService processa evento refund."""
    # Arrange
    repo = AsyncMock()
    auth_service = AsyncMock()
    status_history_service = AsyncMock()
    user_service = AsyncMock()
    pix_gerado_service = AsyncMock()
    purchase_approved_service = AsyncMock()
    refund_service = AsyncMock()

    # Simular que webhook não existe ainda
    repo.get_by_idempotency_key.side_effect = NotFound("Not found")

    # Simular criação de webhook
    mock_webhook = Mock(spec=WebhookEvent)
    mock_webhook.id = 3
    mock_webhook.external_order_id = "order_123"
    repo.create.return_value = mock_webhook

    # Simular que usuário já existe
    mock_user = Mock(spec=User)
    mock_user.email = cakto_webhook_payload_refund.data.customer.email
    user_service.find.return_value = mock_user

    service = WebhookEventService(
        repo=repo,
        auth_service=auth_service,
        status_history_service=status_history_service,
        user_service=user_service,
        pix_gerado_service=pix_gerado_service,
        purchase_approved_service=purchase_approved_service,
        refund_service=refund_service,
    )

    # Act
    response = await service.process(payload=cakto_webhook_payload_refund)

    # Assert
    assert response.success is True
    assert response.event_id == mock_webhook.id

    repo.create.assert_called_once()
    refund_service.process.assert_called_once()
    repo.mark_processed.assert_called_once()


@pytest.mark.asyncio
async def test_webhook_service_skips_already_processed_webhook(
    cakto_webhook_payload_pix_gerado: CaktoWebhookPayload,
):
    """Testa que WebhookEventService pula webhook já processado."""
    # Arrange
    repo = AsyncMock()
    auth_service = AsyncMock()
    status_history_service = AsyncMock()
    user_service = AsyncMock()
    pix_gerado_service = AsyncMock()
    purchase_approved_service = AsyncMock()
    refund_service = AsyncMock()

    # Simular que webhook já existe e foi processado
    mock_webhook = Mock(spec=WebhookEvent)
    mock_webhook.id = 1
    mock_webhook.external_order_id = "order_123"
    mock_webhook.processed = True
    mock_webhook.idempotency_key = "abc123"
    repo.get_by_idempotency_key.return_value = mock_webhook

    service = WebhookEventService(
        repo=repo,
        auth_service=auth_service,
        status_history_service=status_history_service,
        user_service=user_service,
        pix_gerado_service=pix_gerado_service,
        purchase_approved_service=purchase_approved_service,
        refund_service=refund_service,
    )

    # Act
    response = await service.process(payload=cakto_webhook_payload_pix_gerado)

    # Assert
    assert response.success is True
    assert response.message == "Webhook already processed"
    assert response.event_id == mock_webhook.id

    # Não deve criar novo webhook nem processar novamente
    repo.create.assert_not_called()
    pix_gerado_service.process.assert_not_called()


@pytest.mark.asyncio
async def test_webhook_service_increments_error_count_on_failure(
    cakto_webhook_payload_pix_gerado: CaktoWebhookPayload,
):
    """Testa que WebhookEventService incrementa contador de erros em falha."""
    # Arrange
    repo = AsyncMock()
    auth_service = AsyncMock()
    status_history_service = AsyncMock()
    user_service = AsyncMock()
    pix_gerado_service = AsyncMock()
    purchase_approved_service = AsyncMock()
    refund_service = AsyncMock()

    # Simular que webhook não existe ainda
    repo.get_by_idempotency_key.side_effect = NotFound("Not found")

    # Simular criação de webhook
    mock_webhook = Mock(spec=WebhookEvent)
    mock_webhook.id = 1
    repo.create.return_value = mock_webhook

    # Simular que usuário já existe
    mock_user = Mock(spec=User)
    user_service.find.return_value = mock_user

    # Simular erro no processamento
    error_message = "Database error"
    pix_gerado_service.process.side_effect = Exception(error_message)

    service = WebhookEventService(
        repo=repo,
        auth_service=auth_service,
        status_history_service=status_history_service,
        user_service=user_service,
        pix_gerado_service=pix_gerado_service,
        purchase_approved_service=purchase_approved_service,
        refund_service=refund_service,
    )

    # Act & Assert
    with pytest.raises(Exception) as exc_info:
        await service.process(payload=cakto_webhook_payload_pix_gerado)

    assert str(exc_info.value) == error_message
    repo.increment_error_count.assert_called_once_with(mock_webhook.id, error_message)


@pytest.mark.asyncio
async def test_webhook_service_registers_new_user_if_not_exists(
    cakto_webhook_payload_pix_gerado: CaktoWebhookPayload,
):
    """Testa que WebhookEventService registra novo usuário se não existe."""
    # Arrange
    repo = AsyncMock()
    auth_service = AsyncMock()
    status_history_service = AsyncMock()
    user_service = AsyncMock()
    pix_gerado_service = AsyncMock()
    purchase_approved_service = AsyncMock()
    refund_service = AsyncMock()

    # Simular que webhook não existe ainda
    repo.get_by_idempotency_key.side_effect = NotFound("Not found")

    # Simular criação de webhook
    mock_webhook = Mock(spec=WebhookEvent)
    mock_webhook.id = 1
    mock_webhook.external_order_id = "order_123"
    repo.create.return_value = mock_webhook

    # Simular que usuário não existe
    user_service.find.side_effect = NotFound("User not found")

    # Simular registro de novo usuário
    mock_new_user = Mock(spec=User)
    mock_new_user.email = cakto_webhook_payload_pix_gerado.data.customer.email
    auth_service.register.return_value = mock_new_user

    service = WebhookEventService(
        repo=repo,
        auth_service=auth_service,
        status_history_service=status_history_service,
        user_service=user_service,
        pix_gerado_service=pix_gerado_service,
        purchase_approved_service=purchase_approved_service,
        refund_service=refund_service,
    )

    # Act
    response = await service.process(payload=cakto_webhook_payload_pix_gerado)

    # Assert
    assert response.success is True

    # Verificar que tentou buscar usuário
    user_service.find.assert_called_once()

    # Verificar que registrou novo usuário
    auth_service.register.assert_called_once()
    call_args = auth_service.register.call_args[1]["data"]
    assert call_args.email == cakto_webhook_payload_pix_gerado.data.customer.email
    assert call_args.name == cakto_webhook_payload_pix_gerado.data.customer.name
    assert call_args.phone == cakto_webhook_payload_pix_gerado.data.customer.phone


@pytest.mark.asyncio
async def test_webhook_service_uses_existing_user_if_exists(
    cakto_webhook_payload_pix_gerado: CaktoWebhookPayload,
):
    """Testa que WebhookEventService usa usuário existente se já existe."""
    # Arrange
    repo = AsyncMock()
    auth_service = AsyncMock()
    status_history_service = AsyncMock()
    user_service = AsyncMock()
    pix_gerado_service = AsyncMock()
    purchase_approved_service = AsyncMock()
    refund_service = AsyncMock()

    # Simular que webhook não existe ainda
    repo.get_by_idempotency_key.side_effect = NotFound("Not found")

    # Simular criação de webhook
    mock_webhook = Mock(spec=WebhookEvent)
    mock_webhook.id = 1
    mock_webhook.external_order_id = "order_123"
    repo.create.return_value = mock_webhook

    # Simular que usuário já existe
    mock_user = Mock(spec=User)
    mock_user.email = cakto_webhook_payload_pix_gerado.data.customer.email
    user_service.find.return_value = mock_user

    service = WebhookEventService(
        repo=repo,
        auth_service=auth_service,
        status_history_service=status_history_service,
        user_service=user_service,
        pix_gerado_service=pix_gerado_service,
        purchase_approved_service=purchase_approved_service,
        refund_service=refund_service,
    )

    # Act
    response = await service.process(payload=cakto_webhook_payload_pix_gerado)

    # Assert
    assert response.success is True

    # Verificar que tentou buscar usuário
    user_service.find.assert_called_once()

    # Verificar que NÃO registrou novo usuário
    auth_service.register.assert_not_called()
