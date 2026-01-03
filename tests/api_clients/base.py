from httpx import AsyncClient, Response, HTTPStatusError
from pydantic import BaseModel


class BaseAPIClient:
    """Base class for API clients in tests."""

    def __init__(
        self,
        client: AsyncClient,
        headers: dict | None = None,
    ) -> None:
        
        self._client = client
        self._headers = headers or {}
    
    async def request(
        self,
        method: str,
        url: str,
        headers: dict | None = None,
        body: BaseModel | dict | None = None,
        params: dict | None = None,
    ) -> Response:

        if body is not None and isinstance(body, BaseModel):
            body = body.model_dump(mode='json', exclude_unset=True)

        response = await self._client.request(
            method,
            url,
            headers=headers if headers is not None else self._headers,
            json=body,
            params=params,
        )

        if not (200 <= response.status_code <= 299):
            raise HTTPStatusError(response.text, request=response.request, response=response)
        return response
    
    async def get(
        self,
        url: str,
        headers: dict | None = None,
        body: BaseModel | dict | None = None,
        params: dict | None = None,
    ) -> Response:

        return await self.request(
            method='GET',
            url=url,
            headers=headers,
            body=body,
            params=params,
        )
    
    async def post(
        self,
        url: str,
        headers: dict | None = None,
        body: BaseModel | dict | None = None,
        params: dict | None = None,
    ) -> Response:

        return await self.request(
            method='POST',
            url=url,
            headers=headers,
            body=body,
            params=params,
        )
    
    async def put(
        self,
        url: str,
        headers: dict | None = None,
        body: BaseModel | dict | None = None,
        params: dict | None = None,
    ) -> Response:

        return await self.request(
            method='PUT',
            url=url,
            headers=headers,
            body=body,
            params=params,
        )
    
    async def patch(
        self,
        url: str,
        headers: dict | None = None,
        body: BaseModel | dict | None = None,
    ) -> Response:
        """Faz requisição PATCH."""

        return await self.request(
            method='PATCH',
            url=url,
            headers=headers,
            body=body,
        )
    
    async def delete(
        self,
        url: str,
        headers: dict | None = None,
        body: BaseModel | dict | None = None,
        params: dict | None = None,
    ) -> Response:

        return await self.request(
            method='DELETE',
            url=url,
            headers=headers,
            body=body,
            params=params,
        )
