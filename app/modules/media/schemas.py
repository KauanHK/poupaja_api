from dataclasses import dataclass
from typing import Dict, List, Optional

from pydantic import BaseModel, ConfigDict, HttpUrl, field_validator, model_validator


class ByteSequence(BaseModel):
    """Represents bytes sent as a list or keyed dict."""

    data: List[int]

    model_config = ConfigDict(extra="forbid")

    @model_validator(mode="before")
    @classmethod
    def normalize_source(cls, value):
        if isinstance(value, dict):
            try:
                ordered = [
                    value[key] for key in sorted(value, key=lambda item: int(item))
                ]
            except Exception as exc:  # noqa: BLE001
                raise TypeError("Byte sequence keys must be numeric") from exc
            return {"data": ordered}
        if isinstance(value, list):
            return {"data": value}
        raise TypeError("Byte sequence must be a list or dict with numeric keys")

    @field_validator("data")
    @classmethod
    def validate_byte_values(cls, value: List[int]) -> List[int]:
        if not value:
            raise ValueError("Byte sequence cannot be empty")
        if any((not isinstance(item, int)) or item < 0 or item > 255 for item in value):
            raise ValueError("Each item must be an int between 0 and 255")
        return value

    def as_bytes(self) -> bytes:
        return bytes(self.data)


class WhatsAppAudioRequest(BaseModel):
    """Payload required to decrypt a WhatsApp audio message."""

    url: HttpUrl
    mimetype: Optional[str] = None
    mediaKey: ByteSequence
    fileEncSha256: ByteSequence
    fileSha256: Optional[ByteSequence] = None
    fileLength: Optional[int] = None
    seconds: Optional[int] = None
    mediaKeyTimestamp: Optional[int] = None
    streamingSidecar: Optional[ByteSequence] = None

    model_config = ConfigDict(extra="ignore")

    @model_validator(mode="before")
    @classmethod
    def flatten_nested_ints(cls, values: Dict) -> Dict:
        if not isinstance(values, dict):
            return values

        file_length = values.get("fileLength")
        if isinstance(file_length, dict):
            values["fileLength"] = file_length.get("low")

        media_key_timestamp = values.get("mediaKeyTimestamp")
        if isinstance(media_key_timestamp, dict):
            values["mediaKeyTimestamp"] = media_key_timestamp.get("low")

        return values


@dataclass
class DecryptedAudio:
    content: bytes
    filename: str
    mimetype: str
    size: int
    seconds: Optional[int] = None
