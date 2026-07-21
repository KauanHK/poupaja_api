# poupaja_api

API de controle financeiro pessoal, construída em FastAPI com arquitetura em camadas.

[![Python](https://img.shields.io/badge/python-3.14-blue)](https://www.python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-009688)](https://fastapi.tiangolo.com)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-336791)](https://www.postgresql.org)
[![Licença](https://img.shields.io/badge/licença-MIT-green)](LICENSE)

Backend para registro de transações, categorização de gastos, pagamentos agendados e assinaturas — com integração de pagamentos e processamento de webhooks.

## Arquitetura

O código é organizado por domínio, não por tipo de arquivo. Cada módulo em `app/modules/` carrega o próprio modelo, repositório, serviço, schemas e dependências:

```
app/
├── api/
│   ├── public/          # rotas expostas ao cliente
│   └── internal/        # rotas de uso interno
├── modules/             # domínios da aplicação
│   ├── auth/            # cada um com model, repository,
│   ├── users/           # service, schemas e deps
│   ├── categories/
│   ├── transactions/
│   ├── scheduled_payments/
│   ├── media/
│   └── plans/
├── integrations/        # serviços externos e webhooks
├── core/                # config, segurança, middleware, exceções, log
├── db/                  # sessão, base e Unit of Work
└── common/              # schemas, tipos e paginação compartilhados
```

A separação em camadas mantém a regra de negócio fora das rotas: o endpoint valida a entrada e delega ao serviço, que orquestra repositórios dentro de uma transação.

### Decisões de projeto

- **Unit of Work** (`db/uow.py`) — agrupa operações de repositório numa transação única, com commit ou rollback ao final
- **Assíncrono de ponta a ponta** — SQLAlchemy async com `asyncpg`, sem chamadas bloqueantes no caminho da requisição
- **Application factory** — `create_app()` monta a aplicação, permitindo instâncias isoladas nos testes
- **Tratamento centralizado de erros** — exceções de domínio em `core/exceptions.py`, convertidas em respostas HTTP pelos handlers registrados
- **Webhooks idempotentes** — eventos recebidos são persistidos com chave de idempotência, de modo que reentregas não processam o mesmo evento duas vezes

## Stack

**FastAPI** · **SQLAlchemy** (async) · **Alembic** · **PostgreSQL** · **Pydantic v2** · **JWT** (python-jose + passlib/bcrypt) · **pytest** (asyncio)

## Como rodar

### Docker

```bash
cp .env.example .env      # preencha as variáveis
docker compose up --build
```

### Local

```bash
cp .env.example .env
uv sync
uv run alembic upgrade head
uv run uvicorn app.main:app --reload
```

Documentação interativa em `http://localhost:8000/docs`.

## Testes

```bash
uv run pytest
```

A suíte cobre serviços (`tests/modules/`) e endpoints (`tests/api/`), com clientes de teste dedicados em `tests/api_clients/`.

## Variáveis de ambiente

Todas listadas em [`.env.example`](.env.example): conexão com o banco, segredo e expiração do JWT, e os segredos de integração. Nenhum valor real é versionado.

## Licença

[MIT](LICENSE)
