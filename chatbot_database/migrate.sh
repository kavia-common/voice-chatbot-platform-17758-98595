#!/usr/bin/env bash
# Non-interactive example migration runner using psql (PostgreSQL).
# Usage:
#   DB_URL="postgresql://USER:PASSWORD@HOST:5432/DB_NAME" ./migrate.sh

set -euo pipefail

if [[ -z "${DB_URL:-}" ]]; then
  echo "ERROR: DB_URL environment variable is required. Example: postgresql://USER:PASSWORD@HOST:5432/DB_NAME"
  exit 1
fi

echo "Applying migrations to ${DB_URL}"
for f in migrations/*.sql; do
  echo "Running $f ..."
  psql "$DB_URL" -v ON_ERROR_STOP=1 -f "$f"
done
echo "All migrations applied."
