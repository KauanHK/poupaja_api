"""Dependências para Cakto."""

from typing import Annotated
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.deps import DBSession
from app.modules.cakto.service import CaktoWebhookService


def get_cakto_service(db: DBSession) -> CaktoWebhookService:
    """Factory para criar CaktoWebhookService."""
    return CaktoWebhookService(db)


CaktoServiceDep = Annotated[CaktoWebhookService, Depends(get_cakto_service)]
