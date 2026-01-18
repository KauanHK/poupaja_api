"""Service to handle 'PIX gerado' webhook events from Cakto."""

from datetime import datetime, timedelta

from app.modules.cakto.webhook_event.schemas import CaktoCustomerData, CaktoProductData
from app.modules.cakto.order_status_history.service import OrderStatusHistoryService
from app.modules.cakto.webhook_event.schemas import CaktoWebhookPayload
from app.integrations.cakto.modules.orders.service import CaktoOrdersApiService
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
        payload: CaktoWebhookPayload,
    ) -> None:
        """
        Processa o evento de webhook 'pix_gerado'.

        :param payload: Body da requisição do webhook
        :type payload: CaktoWebhookPayload

        :param webhook_id: ID do evento do webhook
        :type webhook_id: int
        """

        await self._get_or_register_user(
            customer=payload.data.customer,
            product=payload.data.product,
        )
        order = payload.data

        await self.status_history_service.create(
            data=OrderStatusHistoryCreate(
                order_id=order.id,
                old_status=None,
                new_status=order.status,
            )
        )

    async def _get_or_register_user(
        self,
        customer: CaktoCustomerData,
        product: CaktoProductData,
    ) -> User:
        """
        Busca um usuário existente ou registra um novo.

        Args:
            customer (CaktoCustomerData):
                Dados do cliente recebido.
            product (CaktoProductData):
                Dados do produto associado ao pedido.
        """

        try:
            return await self.user_service.find(email=customer.email)
        except NotFound:
            return await self._register_user(customer=customer, product=product)

    async def _register_user(
        self,
        customer: CaktoCustomerData,
        product: CaktoProductData,
    ) -> User:
        """
        Converte CaktoCustomerData para UserCreate.

        Args:
            customer (CaktoCustomerData):
                Dados do cliente recebidos do webhook.
            product (CaktoProductData):
                Dados do produto associado ao pedido.
        """

        # Tratamento temporário para a definição da expiração
        expirations = {
            "Poupa Já - Assistente Financeiro - Mensal - Básico": (30, False),
            "Poupa Já - Assistente Financeiro Anual - Básico": (365, False),
            "Poupa Já - Assistente Financeiro - Mensal - Premium": (30, True),
            "Poupa Já -  Assistente Financeiro -  Anual - Premium": (365, True),
        }

        expiration = expirations.get(product.name)
        if expiration is None:
            raise NotFound(f"Produto não mapeado para expiração: {product.name}")

        return await self.auth_service.register(
            data=UserCreate(
                name=customer.name,
                phone=customer.phone,
                email=customer.email,
                doc_type=customer.docType,
                doc_number=customer.docNumber,
                password=customer.docNumber or customer.phone,
                expiration=datetime.now() + timedelta(days=expiration[0]),
                is_premium=expiration[1],
            )
        )
