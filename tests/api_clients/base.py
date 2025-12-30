from fastapi.testclient import TestClient
from httpx import Response
from pydantic import BaseModel


class BaseAPIClient:
    """Base class for API clients in tests."""

    def __init__(
        self,
        client: TestClient,
        headers: dict | None = None,
    ) -> None:
        
        self._client = client
        self._headers = headers or {}
    
    def request(
        self,
        method: str,
        url: str,
        headers: dict | None = None,
        body: BaseModel | dict | None = None,
        params: dict | None = None,
    ) -> Response:

        if body is not None and isinstance(body, BaseModel):
            body = body.model_dump(mode='json', exclude_unset=True)

        response = self._client.request(
            method,
            url,
            headers=headers if headers is not None else self._headers,
            json=body,
            params=params,
        )

        response.raise_for_status()
        return response
    
    def get(
        self,
        url: str,
        headers: dict | None = None,
        body: dict | None = None,
        params: dict | None = None,
    ) -> Response:

        return self.request(
            method='GET',
            url=url,
            headers=headers,
            body=body,
            params=params,
        )
    
    def post(
        self,
        url: str,
        headers: dict | None = None,
        body: dict | None = None,
        params: dict | None = None,
    ) -> Response:

        return self.request(
            method='POST',
            url=url,
            headers=headers,
            body=body,
            params=params,
        )
    
    def put(
        self,
        url: str,
        headers: dict | None = None,
        body: dict | None = None,
        params: dict | None = None,
    ) -> Response:

        return self.request(
            method='PUT',
            url=url,
            headers=headers,
            body=body,
            params=params,
        )
    
    def delete(
        self,
        url: str,
        headers: dict | None = None,
        body: dict | None = None,
        params: dict | None = None,
    ) -> Response:

        return self.request(
            method='DELETE',
            url=url,
            headers=headers,
            body=body,
            params=params,
        )
