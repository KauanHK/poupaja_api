from fastapi.testclient import TestClient


class BaseAPIClient:
    """Base class for API clients in tests."""

    def __init__(
        self,
        client: TestClient,
        headers: dict | None = None,
    ) -> None:
        
        self._client = client
        self._headers = headers or {}
