from pydantic import BaseModel, TypeAdapter
from httpx import AsyncClient, Response

from typing import TypeVar

SchemaT = TypeVar("SchemaT", bound=BaseModel)


class BaseAPIClient:

    def __init__(
        self,
        client: AsyncClient,
    ) -> None:
        
        self.client = client

    def validate(self, response: Response, schema: type[SchemaT]) -> SchemaT:
        assert response.status_code < 400, f"Erro {response.status_code}: {response.text}"
        return schema.model_validate(response.json())

    def validate_list(self, response: Response, schema: type[SchemaT]) -> list[SchemaT]:
        assert response.status_code < 400, f"Erro {response.status_code}: {response.text}"
        adapter = TypeAdapter(list[schema])
        return adapter.validate_python(response.json())
