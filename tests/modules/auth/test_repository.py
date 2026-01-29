"""
Testes para o repositório de autenticação.
"""

import pytest
from unittest.mock import AsyncMock, MagicMock

from app.core.exceptions import AlreadyExists, UniqueConstraintViolation
from app.modules.auth.repository import AuthRepository
from app.modules.users.model import User


@pytest.mark.asyncio
async def test_register_success(monkeypatch):
    session = MagicMock()
    repo = AuthRepository(session=session)

    user = User(id=2)

    # Mock do SessionManager interno
    monkeypatch.setattr(
        repo,
        "sessions_manager",
        MagicMock(
            add=MagicMock(),
            flush=AsyncMock(),
            refresh=AsyncMock(),
        ),
    )

    result = await repo.register(user)

    repo.sessions_manager.add.assert_called_once_with(user)
    repo.sessions_manager.flush.assert_awaited_once()
    repo.sessions_manager.refresh.assert_awaited_once_with(user)
    assert result is user


@pytest.mark.asyncio
async def test_register_unique_constraint_violation(monkeypatch):
    session = MagicMock()
    repo = AuthRepository(session=session)

    user = User()

    async def raise_unique():
        raise UniqueConstraintViolation("duplicate key")

    monkeypatch.setattr(
        repo,
        "sessions_manager",
        MagicMock(
            add=MagicMock(),
            flush=AsyncMock(side_effect=raise_unique),
            refresh=AsyncMock(),
        ),
    )

    with pytest.raises(AlreadyExists) as exc:
        await repo.register(user)

    assert "email ou telefone" in str(exc.value)
