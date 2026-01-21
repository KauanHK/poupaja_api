"""Service to handle 'PIX gerado' webhook events from Cakto."""

from datetime import datetime, timedelta

from app.modules.cakto.webhook_event.schemas import CaktoCustomerData, CaktoProductData
from app.modules.cakto.order_status_history.service import OrderStatusHistoryService
from app.modules.cakto.webhook_event.schemas import CaktoWebhookData
from app.modules.cakto.order_status_history.schemas import OrderStatusHistoryCreate

from app.modules.users.model import User
from app.modules.users.service import UserService
from app.modules.users.schemas import UserCreate
from app.modules.auth.service import AuthService
from app.core.exceptions import NotFound


class PixGeradoService:
    """Service para processar eventos de webhook 'pix_gerado'."""

    def __init__(
        self,
        auth_service: AuthService,
        user_service: UserService,
        status_history_service: OrderStatusHistoryService,
    ) -> None:
        """
        Service para processar eventos de webhook 'pix_gerado'.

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
        Processa o evento de webhook 'pix_gerado'.

        :param payload: Body da requisição do webhook
        :type payload: CaktoWebhookPayload

        :param webhook_id: ID do evento do webhook
        :type webhook_id: int
        """

        await self.status_history_service.create(
            data=OrderStatusHistoryCreate(
                order_id=data.id,
                old_status=None,
                new_status=data.status,
            )
        )

    
