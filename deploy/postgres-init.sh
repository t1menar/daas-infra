#!/bin/sh
# Роли локального стенда. Пароль берётся из окружения контейнера, в репозитории его нет.
# PostgreSQL 16 не даёт PUBLIC право CREATE на схеме public, поэтому migrator
# не может создать schema_migrations без явного GRANT. Владелец схемы нужен,
# чтобы REVOKE и GRANT внутри миграции core не остались предупреждением.
set -eu

if [ -z "${DAAS_ROLE_PASSWORD:-}" ]; then
  echo "DAAS_ROLE_PASSWORD is required" >&2
  exit 1
fi

if [ -z "${POSTGRES_DB:-}" ]; then
  echo "POSTGRES_DB is required" >&2
  exit 1
fi

psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" \
  -v role_password="$DAAS_ROLE_PASSWORD" \
  -v db_name="$POSTGRES_DB" <<'SQL'
SELECT format('CREATE ROLE %I LOGIN PASSWORD %L', role_name, :'role_password')
FROM (VALUES ('daas_migrator'), ('daas_core'), ('daas_analyzer')) AS roles(role_name)
WHERE NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = role_name)
\gexec

ALTER SCHEMA public OWNER TO daas_migrator;

GRANT USAGE, CREATE ON SCHEMA public TO daas_migrator;

SELECT format('GRANT CREATE ON DATABASE %I TO daas_migrator', :'db_name')
\gexec
SQL
