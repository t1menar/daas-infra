#!/usr/bin/env bash
# Копирует demo-services в .demo-work и делает в каждой копии один коммит.
# Автор, дата и сообщение фиксированы, поэтому sha первого коммита стабилен.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
WORK="${1:-$ROOT/.demo-work}"
export GIT_AUTHOR_NAME=daas-demo
export GIT_AUTHOR_EMAIL=demo@daas.local
export GIT_AUTHOR_DATE=2026-12-01T00:00:00+00:00
export GIT_COMMITTER_NAME=daas-demo
export GIT_COMMITTER_EMAIL=demo@daas.local
export GIT_COMMITTER_DATE=2026-12-01T00:00:00+00:00

rm -rf "$WORK"
mkdir -p "$WORK"

copy_repo() {
  local src="$1"
  local dest="$2"
  mkdir -p "$(dirname "$dest")"
  rm -rf "$dest"
  cp -a "$src" "$dest"
  find "$dest" -type d -exec chmod 755 {} \;
  find "$dest" -type f -exec chmod 644 {} \;
  git -C "$dest" init -b main >/dev/null
  git -C "$dest" config core.autocrlf false
  git -C "$dest" config commit.gpgsign false
  git -C "$dest" add --all
  git -C "$dest" -c commit.gpgsign=false commit -m init >/dev/null
}

repos=()
while IFS= read -r rel; do
  repos+=("$rel")
done < <(
  cd "$ROOT/demo-services"
  printf '%s\n' a-checkout b-inventory c-billing fraud-detector
  find boutique load -mindepth 1 -maxdepth 1 -type d | sort
)

for rel in "${repos[@]}"; do
  copy_repo "$ROOT/demo-services/$rel" "$WORK/$rel"
done

{
  for rel in "${repos[@]}"; do
    sha="$(git -C "$WORK/$rel" rev-parse HEAD)"
    printf '%s %s\n' "$rel" "$sha"
  done
} > "$WORK/init-shas.txt"

echo "demo git repos: $WORK"
