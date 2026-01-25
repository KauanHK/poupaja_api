"""Filtros para busca de usuários."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class UserFilters:
    """Filtros para busca de usuários."""

    email: str | None = None
    phone: str | None = None
    is_admin: bool | None = None
    is_verified: bool | None = None
    is_active: bool | None = None
