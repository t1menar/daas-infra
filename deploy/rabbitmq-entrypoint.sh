#!/bin/sh
# Подставляет consumer_timeout и пользователя брокера в definitions и запускает штатный entrypoint.
set -eu

timeout="${DAAS_RABBIT_CONSUMER_TIMEOUT_MS:-1800000}"
user="${RABBITMQ_DEFAULT_USER:-daas}"
pass="${RABBITMQ_DEFAULT_PASS:-}"

case "$timeout" in
  ''|*[!0-9]*)
    echo "DAAS_RABBIT_CONSUMER_TIMEOUT_MS must be an integer" >&2
    exit 1
    ;;
esac

if [ -z "$pass" ]; then
  echo "RABBITMQ_DEFAULT_PASS is required" >&2
  exit 1
fi

case "$user" in
  *[!A-Za-z0-9_-]*)
    echo "RABBITMQ_DEFAULT_USER has unsupported characters" >&2
    exit 1
    ;;
esac

awk \
  -v timeout="$timeout" \
  -v user="$user" \
  -v pass="$pass" '
function jesc(s) {
  gsub(/\\/, "\\\\", s)
  gsub(/"/, "\\\"", s)
  gsub(/\r/, "\\r", s)
  gsub(/\n/, "\\n", s)
  gsub(/\t/, "\\t", s)
  gsub(/&/, "\\&", s)
  return s
}
{
  gsub(/"consumer-timeout": 1800000/, "\"consumer-timeout\": " timeout)
  gsub(/__RABBITMQ_DEFAULT_USER__/, user)
  gsub(/__RABBITMQ_DEFAULT_PASS__/, jesc(pass))
  print
}
' /etc/rabbitmq/definitions.json.template > /tmp/daas-definitions.json

chmod 644 /tmp/daas-definitions.json
grep -q "\"consumer-timeout\": ${timeout}" /tmp/daas-definitions.json

exec docker-entrypoint.sh "$@"
