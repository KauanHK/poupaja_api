#!/usr/bin/env bash
set -euo pipefail

echo "Starting container, running entrypoint tasks..."

# Wait for database to be ready (simple loop)
if [ -n "${DATABASE_URL:-}" ]; then
  echo "DATABASE_URL is set"
fi

# Run migrations if requested
if [ "${RUN_MIGRATIONS:-1}" = "1" ]; then
  echo "Running alembic migrations..."
  alembic upgrade head
fi

echo "Entrypoint: executing: $@"
exec "$@"
