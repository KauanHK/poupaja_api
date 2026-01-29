"""Service to handle 'PIX gerado' webhook events from Cakto."""

from app.modules.cakto.webhook_event.schemas import CaktoWebhookData

from app.modules.users.service import UserService
from app.modules.auth.service import AuthService


class PixGeradoService:
    """Service para processar eventos de webhook 'pix_gerado'."""

    def __init__(
        self,
        auth_service: AuthService,
        user_service: UserService,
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

        pass
