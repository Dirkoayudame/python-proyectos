#!/usr/bin/env bash
set -euo pipefail

PORTS=(3001 3002 3003 3004 3005 3006 3007 3008)
for p in "${PORTS[@]}"; do
  if lsof -nP -iTCP:"$p" -sTCP:LISTEN >/dev/null 2>&1; then
    echo "[up] :$p"
  else
    echo "[down] :$p"
  fi
done
