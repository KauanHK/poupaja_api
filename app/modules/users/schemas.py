from pydantic import BaseModel, ConfigDict, model_validator

from app.core.exceptions import InvalidSearchCriteria
from app.common.schemas import QueryPaginated, ResponsePaginated
from app.common.types.user import Username, Email, Phone, PlainPassword, ExpirationDate
from app.common.types.common import (
    Id,
    CreatedAt,
    DatetimeUTC,
    UpdatedAt,
)
from app.modules.plans.schemas import Plan


class UserBase(BaseModel):
    """
    Campos compartilhados entre Criação, Leitura e Atualização.
    """

    username: Username
    phone: Phone
    email: Email
    doc_type: str | None = None
    doc_number: str | None = None


class UserCreate(UserBase):
    """
    Input para criar um novo usuário.
    """

    password: PlainPassword
    is_admin: bool = False
    is_premium: bool = False
    is_active: bool = False
    plan: Plan

    model_config = ConfigDict(from_attributes=True, extra="forbid")


class UserRead(UserBase):
    """
    Output (Resposta da API).
    Reflete exatamente o estado no Banco de Dados.
    """

    id: Id
    created_at: CreatedAt
    updated_at: UpdatedAt | None = None
    last_login: DatetimeUTC | None = None

    is_active: bool
    is_admin: bool
    is_verified: bool
    is_premium: bool
    expiration: ExpirationDate

    model_config = ConfigDict(from_attributes=True, extra="forbid")


class UserUpdate(BaseModel):
    """
    Input para atualização (PATCH).
    Todos os campos devem ser opcionais.
    """

    username: Username | None = None
    phone: Phone | None = None
    email: Email | None = None
    doc_type: str | None = None
    doc_number: str | None = None
    password: PlainPassword | None = None
    is_active: bool | None = None
    is_premium: bool | None = None
    expiration: ExpirationDate | None = None

    model_config = ConfigDict(from_attributes=True, extra="forbid")


class QueryUsers(QueryPaginated):
    """Queries para consulta de transações."""

    phone: str | None = None
    email: str | None = None
    is_admin: bool | None = None
    is_verified: bool | None = None
    is_active: bool | None = None


class UserPaginated(ResponsePaginated[UserRead]):
    """Resposta paginada de usuários."""


class UserSearchParams(BaseModel):
    phone: Phone | None = None
    email: Email | None = None

    @model_validator(mode="after")
    def check_only_one_param(self):

        provided_params = self.model_dump(
            exclude_unset=True,
            exclude_none=True,
        )
        if not provided_params:
            raise InvalidSearchCriteria("Você deve fornecer phone ou email.")
        if len(provided_params) > 1:
            raise InvalidSearchCriteria("Você deve fornecer apenas um dos parâmetros: phone ou email.")

        return self
