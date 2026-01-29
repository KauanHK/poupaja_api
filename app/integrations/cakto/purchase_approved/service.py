"""Service to handle 'purchase_approved' webhook events from Cakto."""

from datetime import datetime, timedelta, timezone

from app.modules.cakto.webhook_event.schemas import (
    CaktoProductData,
    CaktoWebhookData,
)
from app.modules.users.service import UserService
from app.modules.auth.service import AuthService
from app.core.exceptions import NotFound


class PurchaseApprovedService:
    """Service para processar eventos de webhook 'purchase_approved'."""

    def __init__(
        self,
        auth_service: AuthService,
        user_service: UserService,
    ) -> None:
        """
        Service para processar eventos de webhook 'purchase_approved'.

        :param auth_service: Service de autenticação
        :type auth_service: AuthService

        :param user_service: Service de usuários
        :type user_service: UserService
        """

        self.auth_service = auth_service
        self.user_service = user_service

    async def process(
        self,
        data: CaktoWebhookData,
    ) -> None:
        """
        Processa o evento de webhook 'purchase_approved'.

        :param data: Body da requisição do webhook
        :type data: CaktoWebhookData
        """

        # Encontrar usuário
        user = await self.user_service.get_by_email(email=data.customer.email)

        # Ao aprovar a compra, ativar o usuário
        expiration_days = self._get_product_expiration_days(product=data.product)
        user.expiration = datetime.now(timezone.utc) + timedelta(days=expiration_days)

        # Ativar usuário e definir expiração
        await self.user_service.activate(user=user)

    def _get_product_expiration_days(self, product: CaktoProductData) -> int:
        """
        Retorna (dias de expiração, flag premium) com base no produto.

        Mantém a mesma lógica de PixGeradoService para consistência.
        """

        expirations = {
            "Poupa Já - Assistente Financeiro - Mensal - Básico": 30,
            "Poupa Já - Assistente Financeiro Anual - Básico": 365,
            "Poupa Já - Assistente Financeiro - Mensal - Premium": 30,
            "Poupa Já - Assistente Financeiro - Anual - Premium": 365,
        }

        expiration_days = expirations.get(product.name.replace("  ", " "))
        if expiration_days is None:
            raise NotFound(f"Produto desconhecido: {product.name}")
        return expiration_days
