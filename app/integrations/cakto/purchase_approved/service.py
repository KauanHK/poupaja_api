"""Service to handle 'purchase_approved' webhook events from Cakto."""

from datetime import datetime, timedelta

from app.modules.cakto.webhook_event.schemas import (
    CaktoProductData,
    CaktoWebhookData,
)
from app.modules.cakto.order_status_history.service import OrderStatusHistoryService
from app.modules.cakto.order_status_history.schemas import OrderStatusHistoryCreate

from app.modules.users.service import UserService
from app.modules.auth.service import AuthService
from app.core.exceptions import NotFound


class PurchaseApprovedService:
    """Service para processar eventos de webhook 'purchase_approved'."""

    def __init__(
        self,
        auth_service: AuthService,
        user_service: UserService,
        status_history_service: OrderStatusHistoryService,
    ) -> None:
        """
        Service para processar eventos de webhook 'purchase_approved'.

        :param auth_service: Service de autenticação
        :type auth_service: AuthService

        :param user_service: Service de usuários
        :type user_service: UserService

        :param status_history_service: Service de histórico de status de pedidos
        :type status_history_service: OrderStatusHistoryService
        """

        self.auth_service = auth_service
        self.user_service = user_service
        self.status_history_service = status_history_service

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
        user = await self.user_service.find(
            email=data.customer.email
        )

        # Ao aprovar a compra, ativar o usuário
        expiration_days = self._get_product_expiration_days(
            product=data.product
        )

        # Ativar usuário e definir expiração
        await self.user_service.activate(
            user=user,
            expiration=datetime.now() + timedelta(days=expiration_days)
        )

        # Registrar histórico de status do pedido
        await self.status_history_service.create(
            data=OrderStatusHistoryCreate(
                order_id=data.id,
                old_status=None,
                new_status=data.status,
            )
        )

    def _get_product_expiration_days(self, product: CaktoProductData) -> int:
        """
        Retorna (dias de expiração, flag premium) com base no produto.

        Mantém a mesma lógica de PixGeradoService para consistência.
        """

        expirations = {
            "Poupa Já - Assistente Financeiro - Mensal - Básico": 30,
            "Poupa Já - Assistente Financeiro Anual - Básico": 365,
            "Poupa Já - Assistente Financeiro - Mensal - Premium": 30,
            "Poupa Já -  Assistente Financeiro -  Anual - Premium": 365,
        }

        expiration_days = expirations.get(product.name)
        if expiration_days is None:
            raise NotFound(f"Produto desconhecido: {product.name}")
        return expiration_days
    