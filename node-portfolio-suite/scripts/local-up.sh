#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

SERVICES=(
  "01_express_crud_api:3001"
  "02_realtime_chat_socketio:3002"
  "03_auth_jwt_api:3003"
  "04_ecommerce_api_sqlite:3004"
  "05_file_upload_service:3005"
  "06_realtime_notifications:3006"
  "07_job_queue_bullmq:3007"
  "08_graphql_api:3008"
)

TARGET="${1:-all}"

start_service() {
  local name="$1"
  local port="$2"
  local pid_file="$ROOT/.pids/${name}.pid"
  local log_file="$ROOT/.logs/${name}.log"

  if lsof -nP -iTCP:"$port" -sTCP:LISTEN >/dev/null 2>&1; then
    echo "[skip] $name already listening on :$port"
    return
  fi

  echo "[start] $name on :$port"
  (
    cd "$ROOT/$name"
    if [ ! -d node_modules ]; then
      NODE_TLS_REJECT_UNAUTHORIZED=0 npm install --registry https://registry.npmjs.org/ --strict-ssl=false
    fi
    nohup npm run dev >"$log_file" 2>&1 &
    echo $! > "$pid_file"
  )
}

for entry in "${SERVICES[@]}"; do
  name="${entry%%:*}"
  port="${entry##*:}"

  if [ "$TARGET" = "all" ] || [ "$TARGET" = "$name" ] || [ "$TARGET" = "${name%%_*}" ]; then
    start_service "$name" "$port"
  fi
done

echo "Local services started. Check with: ./scripts/local-status.sh"
