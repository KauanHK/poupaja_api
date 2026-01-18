from httpx import AsyncClient


class BaseCaktoApiService:

    def __init__(self, client: AsyncClient) -> None:

        self._client = client
