from typing import Annotated

from fastapi import Depends

from app.modules.media.service import WhatsAppMediaService


def get_whatsapp_media_service() -> WhatsAppMediaService:
    return WhatsAppMediaService()


WhatsAppMediaServiceDep = Annotated[
    WhatsAppMediaService, Depends(get_whatsapp_media_service)
]
