#!/bin/sh
# Профиль test: часы стенда, мост Nginx и рабочая копия демо.
set -eu

ROOT="$(CDPATH= cd -- "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

if [ ! -d .demo-work/a-checkout/.git ]; then
  bash scripts/init-demo-repos.sh "$ROOT/.demo-work"
fi

bridge_dir="${DAAS_BRIDGE_HOST_DIR:-$ROOT/.bridge}"
mkdir -p "$bridge_dir"

export DAAS_PROFILE=test
export DAAS_CLOCK_NOW=2026-12-02T00:00:00Z
export DAAS_STALE_AFTER_DAYS=90
export DAAS_NGINX_BRIDGE_CONF=./deploy/nginx-bridge.conf

exec docker compose --profile test "$@"
