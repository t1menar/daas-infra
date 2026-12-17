#!/bin/sh
# Роли локального стенда. Пароль берётся из окружения контейнера, в репозитории его нет.
set -eu

if [ -z "${DAAS_ROLE_PASSWORD:-}" ]; then
  echo "DAAS_ROLE_PASSWORD is required" >&2
  exit 1
fi

psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" \
  -v role_password="$DAAS_ROLE_PASSWORD" <<'SQL'
SELECT format('CREATE ROLE %I LOGIN PASSWORD %L', role_name, :'role_password')
FROM (VALUES ('daas_migrator'), ('daas_core'), ('daas_analyzer')) AS roles(role_name)
WHERE NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = role_name)
\gexec
SQL
