# """Testes completos para endpoints de lembretes de pagamento."""

# from decimal import Decimal
# import pytest
# from httpx import HTTPStatusError
# from faker import Faker

# from app.schemas.payment_reminders import (
#     PaymentReminderCreate,
#     PaymentReminderRead,
# )
# from app.schemas.payments import PaymentCreate
# from app.models.cakto.payments import PaymentStatus
# from datetime import datetime, timedelta

# from tests.api_clients.payment_reminders import PaymentReminders
# from tests.api_clients.payments import Payments

# fake = Faker("pt_BR")


# # ============================================================================
# # Fixtures
# # ============================================================================


# @pytest.fixture
# async def payment_pix_gerado(payments: Payments, test_user: dict) -> dict:
#     """Cria um pagamento com status PIX_GERADO para testes de lembretes."""
#     payment_data = PaymentCreate(
#         user_id=test_user["id"],
#         amount=Decimal("99.90"),
#         status=PaymentStatus.PIX_GERADO.value,
#         pix_qr_code="00020126580014br.gov.bcb.pix0136test123456789",
#         expires_at=datetime.now() + timedelta(hours=24),
#     )
#     response = await payments.create(payload=payment_data)
#     return response.json()


# @pytest.fixture
# async def payment_approved(payments: Payments, test_user: dict) -> dict:
#     """Cria um pagamento aprovado para testar que não pode criar lembrete."""
#     payment_data = PaymentCreate(
#         user_id=test_user["id"],
#         amount=Decimal("199.90"),
#         status=PaymentStatus.PURCHASE_APPROVED.value,
#         pix_qr_code="00020126580014br.gov.bcb.pix0136test987654321",
#         expires_at=datetime.now() + timedelta(hours=24),
#     )
#     response = await payments.create(payload=payment_data)
#     return response.json()


# @pytest.fixture
# def reminder_create(payment_pix_gerado: dict) -> PaymentReminderCreate:
#     """Dados válidos para criar lembrete de pagamento."""
#     return PaymentReminderCreate(
#         payment_id=payment_pix_gerado["id"],
#         sent_at=datetime.now(),
#     )


# @pytest.fixture
# def reminder_create_with_error(payment_pix_gerado: dict) -> PaymentReminderCreate:
#     """Dados válidos para criar lembrete com erro."""
#     return PaymentReminderCreate(
#         payment_id=payment_pix_gerado["id"],
#         sent_at=datetime.now(),
#         error_message="Falha ao enviar notificação",
#     )


# # ============================================================================
# # Testes de Criação - Bot Secret
# # ============================================================================


# @pytest.mark.auth_bot
# async def test_create_reminder_with_bot(
#     payment_reminders: PaymentReminders,
#     reminder_create: PaymentReminderCreate,
# ):
#     """Testa criação de lembrete usando bot secret."""

#     response = await payment_reminders.create(payload=reminder_create)

#     assert response.status_code == 201
#     reminder = PaymentReminderRead.model_validate(response.json())
#     assert reminder.payment_id == reminder_create.payment_id
#     assert reminder.success == True
#     assert reminder.error_message is None
#     assert reminder.id > 0


# @pytest.mark.auth_bot
# async def test_create_reminder_with_error_with_bot(
#     payment_reminders: PaymentReminders,
#     reminder_create_with_error: PaymentReminderCreate,
# ):
#     """Testa criação de lembrete com erro usando bot secret."""

#     response = await payment_reminders.create(payload=reminder_create_with_error)

#     assert response.status_code == 201
#     reminder = PaymentReminderRead.model_validate(response.json())
#     assert reminder.payment_id == reminder_create_with_error.payment_id
#     assert reminder.success == False
#     assert reminder.error_message == "Falha ao enviar notificação"


# @pytest.mark.auth_bot
# async def test_create_reminder_for_approved_payment_fails(
#     payment_reminders: PaymentReminders,
#     payment_approved: dict,
# ):
#     """Testa que não é possível criar lembrete para pagamento aprovado."""

#     reminder_data = PaymentReminderCreate(
#         payment_id=payment_approved["id"],
#         sent_at=datetime.now(),
#     )

#     with pytest.raises(HTTPStatusError) as exc_info:
#         await payment_reminders.create(payload=reminder_data)

#     assert exc_info.value.response.status_code in [400, 422]


# @pytest.mark.auth_bot
# async def test_create_reminder_for_nonexistent_payment_fails(
#     payment_reminders: PaymentReminders,
# ):
#     """Testa que não é possível criar lembrete para pagamento inexistente."""

#     reminder_data = PaymentReminderCreate(
#         payment_id=999999,
#         sent_at=datetime.now(),
#     )

#     with pytest.raises(HTTPStatusError) as exc_info:
#         await payment_reminders.create(payload=reminder_data)

#     assert exc_info.value.response.status_code == 404


# # ============================================================================
# # Testes de Leitura - Bot Secret
# # ============================================================================


# @pytest.mark.auth_bot
# async def test_get_reminder_by_id_with_bot(
#     payment_reminders: PaymentReminders,
#     reminder_create: PaymentReminderCreate,
# ):
#     """Testa busca de lembrete por ID usando bot secret."""

#     # Cria lembrete
#     create_response = await payment_reminders.create(payload=reminder_create)
#     reminder_id = create_response.json()["id"]

#     # Busca por ID
#     response = await payment_reminders.get_by_id(reminder_id=reminder_id)

#     assert response.status_code == 200
#     reminder = PaymentReminderRead.model_validate(response.json())
#     assert reminder.id == reminder_id
#     assert reminder.payment_id == reminder_create.payment_id


# @pytest.mark.auth_bot
# async def test_get_reminder_not_found(payment_reminders: PaymentReminders):
#     """Testa busca de lembrete inexistente."""

#     with pytest.raises(HTTPStatusError) as exc_info:
#         await payment_reminders.get_by_id(reminder_id=999999)

#     assert exc_info.value.response.status_code == 404


# @pytest.mark.auth_bot
# async def test_list_reminders_with_bot(
#     payment_reminders: PaymentReminders,
#     reminder_create: PaymentReminderCreate,
# ):
#     """Testa listagem de lembretes com paginação."""

#     # Cria alguns lembretes
#     await payment_reminders.create(payload=reminder_create)
#     await payment_reminders.create(payload=reminder_create)

#     # Lista lembretes
#     response = await payment_reminders.list(params={"page": 1, "page_size": 10})

#     assert response.status_code == 200
#     data = response.json()
#     assert "items" in data
#     assert "total" in data
#     assert "page" in data
#     assert "page_size" in data
#     assert len(data["items"]) >= 2


# @pytest.mark.auth_bot
# async def test_list_reminders_filtered_by_payment(
#     payment_reminders: PaymentReminders,
#     reminder_create: PaymentReminderCreate,
#     payment_pix_gerado: dict,
# ):
#     """Testa listagem de lembretes filtrada por pagamento."""

#     # Cria lembretes
#     await payment_reminders.create(payload=reminder_create)
#     await payment_reminders.create(payload=reminder_create)

#     # Lista com filtro de pagamento
#     response = await payment_reminders.list(
#         params={"payment_id": payment_pix_gerado["id"]}
#     )

#     assert response.status_code == 200
#     data = response.json()
#     assert len(data["items"]) >= 2
#     for item in data["items"]:
#         assert item["payment_id"] == payment_pix_gerado["id"]


# @pytest.mark.auth_bot
# async def test_list_reminders_filtered_by_success(
#     payment_reminders: PaymentReminders,
#     reminder_create: PaymentReminderCreate,
#     reminder_create_with_error: PaymentReminderCreate,
# ):
#     """Testa listagem de lembretes filtrada por sucesso."""

#     # Cria lembretes com diferentes status
#     await payment_reminders.create(payload=reminder_create)
#     await payment_reminders.create(payload=reminder_create_with_error)

#     # Lista apenas sucessos
#     response = await payment_reminders.list(params={"success": True})

#     assert response.status_code == 200
#     data = response.json()
#     for item in data["items"]:
#         assert item["success"] == True


# @pytest.mark.auth_bot
# async def test_get_reminders_by_payment_id(
#     payment_reminders: PaymentReminders,
#     reminder_create: PaymentReminderCreate,
#     payment_pix_gerado: dict,
# ):
#     """Testa busca de todos os lembretes de um pagamento."""

#     # Cria lembretes
#     await payment_reminders.create(payload=reminder_create)
#     await payment_reminders.create(payload=reminder_create)

#     # Busca lembretes do pagamento
#     response = await payment_reminders.get_by_payment_id(
#         payment_id=payment_pix_gerado["id"]
#     )

#     assert response.status_code == 200
#     reminders = response.json()
#     assert isinstance(reminders, list)
#     assert len(reminders) >= 2
#     for reminder in reminders:
#         assert reminder["payment_id"] == payment_pix_gerado["id"]


# # ============================================================================
# # Testes de Deleção - Bot Secret
# # ============================================================================


# @pytest.mark.auth_bot
# async def test_delete_reminder_with_bot(
#     payment_reminders: PaymentReminders,
#     reminder_create: PaymentReminderCreate,
# ):
#     """Testa deleção de lembrete."""

#     # Cria lembrete
#     create_response = await payment_reminders.create(payload=reminder_create)
#     reminder_id = create_response.json()["id"]

#     # Deleta lembrete
#     response = await payment_reminders.delete(reminder_id=reminder_id)

#     assert response.status_code == 200

#     # Verifica que não existe mais
#     with pytest.raises(HTTPStatusError) as exc_info:
#         await payment_reminders.get_by_id(reminder_id=reminder_id)

#     assert exc_info.value.response.status_code == 404


# # ============================================================================
# # Testes de Autenticação JWT - Usuário
# # ============================================================================


# @pytest.mark.auth_jwt
# async def test_list_reminders_with_user_token(
#     payment_reminders_as_user: PaymentReminders,
#     payment_reminders: PaymentReminders,
#     reminder_create: PaymentReminderCreate,
# ):
#     """Testa listagem de lembretes com token de usuário."""

#     # Cria lembretes com bot
#     await payment_reminders.create(payload=reminder_create)

#     # Lista com token de usuário
#     response = await payment_reminders_as_user.list()

#     assert response.status_code == 200
#     data = response.json()
#     assert "items" in data


# @pytest.mark.auth_jwt
# async def test_get_reminder_by_id_with_user_token(
#     payment_reminders_as_user: PaymentReminders,
#     payment_reminders: PaymentReminders,
#     reminder_create: PaymentReminderCreate,
# ):
#     """Testa busca de lembrete por ID com token de usuário."""

#     # Cria lembrete com bot
#     create_response = await payment_reminders.create(payload=reminder_create)
#     reminder_id = create_response.json()["id"]

#     # Busca com token de usuário
#     response = await payment_reminders_as_user.get_by_id(reminder_id=reminder_id)

#     assert response.status_code == 200
#     reminder = PaymentReminderRead.model_validate(response.json())
#     assert reminder.id == reminder_id


# @pytest.mark.auth_jwt
# async def test_create_reminder_with_user_token_forbidden(
#     payment_reminders_as_user: PaymentReminders,
#     reminder_create: PaymentReminderCreate,
# ):
#     """Testa que usuário comum não pode criar lembrete."""

#     with pytest.raises(HTTPStatusError) as exc_info:
#         await payment_reminders_as_user.create(payload=reminder_create)

#     assert exc_info.value.response.status_code == 403


# @pytest.mark.auth_jwt
# async def test_delete_reminder_with_user_token_forbidden(
#     payment_reminders_as_user: PaymentReminders,
#     payment_reminders: PaymentReminders,
#     reminder_create: PaymentReminderCreate,
# ):
#     """Testa que usuário comum não pode deletar lembrete."""

#     # Cria lembrete com bot
#     create_response = await payment_reminders.create(payload=reminder_create)
#     reminder_id = create_response.json()["id"]

#     # Tenta deletar com token de usuário
#     with pytest.raises(HTTPStatusError) as exc_info:
#         await payment_reminders_as_user.delete(reminder_id=reminder_id)

#     assert exc_info.value.response.status_code == 403
