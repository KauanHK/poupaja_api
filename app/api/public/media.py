"""Routes for media utilities."""

from fastapi import APIRouter, Response

from app.modules.media.deps import WhatsAppMediaServiceDep
from app.modules.media.schemas import WhatsAppAudioRequest

router = APIRouter()


@router.post(
    "/whatsapp/audio",
    response_description="Decrypted WhatsApp audio",
)
async def decrypt_whatsapp_audio(
    payload: WhatsAppAudioRequest,
    service: WhatsAppMediaServiceDep,
):
    result = await service.decrypt_audio(payload)

    response = Response(
        content=result.content,
        media_type=result.mimetype,
    )
    response.headers["Content-Disposition"] = (
        f'attachment; filename="{result.filename}"'
    )
    response.headers["X-Audio-Size"] = str(result.size)
    if result.seconds is not None:
        response.headers["X-Audio-Seconds"] = str(result.seconds)

    return response
