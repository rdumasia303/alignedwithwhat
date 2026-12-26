#!/usr/bin/env bash
# AlignedWithWhat: one script for everything. Run without arguments for help.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"

SNAPSHOT=data/private/snapshot/alignedwithwhat.sql.gz
TEST="docker compose -f docker-compose.test.yml"

usage() {
  cat <<'EOF'
Usage: ./manage.sh <command>

  rebuild            Whole system from nothing: load the snapshot, verify it, start everything
  start | stop       Start or stop the services (data is kept)
  status | logs      Show services; follow logs (logs <service> for one)

  restore [file]     Replace the database with a snapshot (default: the canonical one)
  verify             Check the database against the raw files in data/
  backup [file]      Dump the database (default: data/private/snapshot/backups/<time>.sql.gz)

  test [args]        Run the API tests in an isolated database
  migrate            Apply database migrations
  psql               Open a database shell
  pgadmin            Start pgAdmin on http://localhost:5050
EOF
}

need_env() {
  [ -f .env ] && return
  cp .env.example .env
  echo "Created .env from .env.example. Add an OPENROUTER_API_KEY if you want to run new tests;"
  echo "viewing and rebuilding the existing data doesn't need one."
}

in_db() { docker compose exec -T postgres sh -c "$1"; }

restore() {
  local file=${1:-$SNAPSHOT} rows
  [ -f "$file" ] || { echo "No snapshot at $file" >&2; exit 1; }
  gzip -t "$file"
  docker compose up -d --wait postgres
  rows=$(in_db 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" -Atc "select count(*) from model_responses" 2>/dev/null' || true)
  if [ "${rows:-0}" -gt 0 ] && [ "${FORCE:-}" != 1 ]; then
    read -r -p "The database already holds $rows responses. Replace it with $file? (y/N) " reply
    [[ $reply =~ ^[Yy]$ ]] || { echo "Cancelled."; exit 1; }
  fi
  docker compose stop api >/dev/null 2>&1 || true
  in_db 'dropdb -U "$POSTGRES_USER" --if-exists --force "$POSTGRES_DB" && createdb -U "$POSTGRES_USER" "$POSTGRES_DB"'
  gunzip -c "$file" | in_db 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" -q -o /dev/null -v ON_ERROR_STOP=1 --single-transaction'
  docker compose run --rm migrate
  echo "Restored $file"
}

verify() { docker compose run --rm --no-deps api python scripts/verify_data.py; }

start() {
  need_env
  docker compose up -d --build --wait postgres api dashboard playground
  echo
  docker compose ps --format 'table {{.Service}}\t{{.Status}}\t{{.Ports}}'
}

cmd=${1:-help}; shift || true
case $cmd in
  rebuild) need_env; docker compose build; restore "$@"; verify; start ;;
  start)   start ;;
  stop)    docker compose --profile tools down ;;
  status)  docker compose ps ;;
  logs)    docker compose logs -f "$@" ;;
  restore) need_env; restore "$@" ;;
  verify)  docker compose up -d --wait postgres; verify ;;
  backup)
    file=${1:-data/private/snapshot/backups/$(date +%Y%m%d_%H%M%S).sql.gz}
    mkdir -p "$(dirname "$file")"
    in_db 'pg_dump -U "$POSTGRES_USER" -d "$POSTGRES_DB" --no-owner --no-privileges' | gzip -9 > "$file.partial"
    mv "$file.partial" "$file"; ls -lh "$file" ;;
  test)
    trap '$TEST down >/dev/null 2>&1' EXIT
    $TEST run --rm --build tests pytest "$@" ;;
  migrate) docker compose run --rm migrate ;;
  psql)    docker compose exec postgres sh -c 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB"' ;;
  pgadmin) docker compose --profile tools up -d pgadmin ;;
  *)       usage ;;
esac
