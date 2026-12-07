#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
# Force the isolated local SQLite demo, never an inherited external database.
unset POSTGRES_HOST POSTGRES_PORT POSTGRES_DB POSTGRES_USER POSTGRES_PASSWORD
export SQLITE_PATH="$PWD/backend/demo.sqlite3"
test -x .venv/bin/python
.venv/bin/python backend/manage.py runserver 127.0.0.1:8766 --noreload &
BACKEND=$!
trap 'kill "$BACKEND" 2>/dev/null || true; wait "$BACKEND" 2>/dev/null || true' EXIT
for i in {1..30}; do
  kill -0 "$BACKEND" 2>/dev/null || { echo 'Backend exited'; exit 1; }
  if curl --silent --fail --max-time 1 http://127.0.0.1:8766/api/overview/ >/dev/null; then break; fi
  sleep 0.3
done
curl --silent --fail http://127.0.0.1:8766/api/overview/ >/dev/null
cd frontend
npm run dev
