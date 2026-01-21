import hashlib
import hmac
import time
from typing import Final

import httpx
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from fastapi import HTTPException, status

from app.modules.media.schemas import DecryptedAudio, WhatsAppAudioRequest


class WhatsAppMediaService:
    """Handles download and decryption of WhatsApp audio messages."""

    HKDF_INFO: Final[bytes] = b"WhatsApp Audio Keys"
    MAC_LENGTH: Final[int] = 10
    AES_BLOCK_SIZE: Final[int] = 16

    def __init__(self, timeout: float = 30.0) -> None:
        self.timeout = timeout

    async def decrypt_audio(self, payload: WhatsAppAudioRequest) -> DecryptedAudio:
        encrypted_data = await self._download_file(str(payload.url))

        self._verify_sha256(
            data=encrypted_data,
            expected=payload.fileEncSha256.as_bytes(),
            field_name="fileEncSha256",
        )

        iv, cipher_key, mac_key = self._derive_keys(payload.mediaKey.as_bytes())

        decrypted = self._decrypt_payload(
            encrypted_data=encrypted_data,
            iv=iv,
            cipher_key=cipher_key,
            mac_key=mac_key,
        )

        if payload.fileSha256 is not None:
            self._verify_sha256(
                data=decrypted,
                expected=payload.fileSha256.as_bytes(),
                field_name="fileSha256",
            )

        if payload.fileLength is not None and payload.fileLength != len(decrypted):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="fileLength does not match decrypted payload size",
            )

        filename = self._build_filename(payload)
        mimetype = payload.mimetype or "audio/ogg"

        return DecryptedAudio(
            content=decrypted,
            filename=filename,
            mimetype=mimetype,
            size=len(decrypted),
            seconds=payload.seconds,
        )

    async def _download_file(self, url: str) -> bytes:
        try:
            async with httpx.AsyncClient(
                follow_redirects=True,
                timeout=self.timeout,
            ) as client:
                response = await client.get(url)
                response.raise_for_status()
                return response.content
        except httpx.HTTPStatusError as exc:
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail=f"Failed to download media: status {exc.response.status_code}",
            ) from exc
        except httpx.RequestError as exc:
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail="Network error while downloading media",
            ) from exc

    def _derive_keys(self, media_key: bytes) -> tuple[bytes, bytes, bytes]:
        hkdf = HKDF(
            algorithm=hashes.SHA256(),
            length=112,
            salt=None,
            info=self.HKDF_INFO,
        )
        expanded = hkdf.derive(media_key)
        iv = expanded[0:16]
        cipher_key = expanded[16:48]
        mac_key = expanded[48:80]
        return iv, cipher_key, mac_key

    def _decrypt_payload(
        self,
        encrypted_data: bytes,
        iv: bytes,
        cipher_key: bytes,
        mac_key: bytes,
    ) -> bytes:
        if len(encrypted_data) <= self.MAC_LENGTH:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Encrypted payload is too small",
            )

        mac = encrypted_data[-self.MAC_LENGTH :]
        ciphertext = encrypted_data[: -self.MAC_LENGTH]

        expected_mac = hmac.new(
            mac_key,
            iv + ciphertext,
            hashlib.sha256,
        ).digest()[: self.MAC_LENGTH]

        if not hmac.compare_digest(mac, expected_mac):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="MAC validation failed",
            )

        if len(ciphertext) % self.AES_BLOCK_SIZE != 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Encrypted payload size is not aligned to block size",
            )

        cipher = Cipher(
            algorithms.AES(cipher_key),
            modes.CBC(iv),
        )
        decryptor = cipher.decryptor()
        padded = decryptor.update(ciphertext) + decryptor.finalize()

        if not padded:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No decrypted data produced",
            )

        padding_length = padded[-1]
        if padding_length < 1 or padding_length > self.AES_BLOCK_SIZE:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid padding length",
            )
        if padding_length > len(padded):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Padding length exceeds decrypted data size",
            )

        return padded[:-padding_length]

    def _verify_sha256(self, data: bytes, expected: bytes, field_name: str) -> None:
        digest = hashlib.sha256(data).digest()
        if not hmac.compare_digest(digest, expected):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"{field_name} does not match provided data",
            )

    def _build_filename(self, payload: WhatsAppAudioRequest) -> str:
        timestamp = payload.mediaKeyTimestamp or int(time.time())
        extension = self._guess_extension(payload.mimetype)
        return f"audio_{timestamp}{extension}"

    def _guess_extension(self, mimetype: str | None) -> str:
        if mimetype is None:
            return ".ogg"
        lowered = mimetype.lower()
        if "ogg" in lowered:
            return ".ogg"
        if "mpeg" in lowered or "mp3" in lowered:
            return ".mp3"
        if "wav" in lowered:
            return ".wav"
        return ".bin"
