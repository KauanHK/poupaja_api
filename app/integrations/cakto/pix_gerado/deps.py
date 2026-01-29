"""Dependências para Cakto."""

from typing import Annotated

from fastapi import Depends

from app.integrations.cakto.pix_gerado.service import PixGeradoService
from app.modules.auth.deps import AuthServiceDep
from app.modules.users.deps import UserServiceDep


def get_cakto_pix_gerado_service(
    auth_service: AuthServiceDep,
    user_service: UserServiceDep,
) -> PixGeradoService:
    """Factory para criar PixGeradoService (processamento de webhooks)."""

    return PixGeradoService(
        auth_service=auth_service,
        user_service=user_service,
    )


CaktoPixGeradoServiceDep = Annotated[
    PixGeradoService, Depends(get_cakto_pix_gerado_service)
]
