#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

TARGET="${1:-all}"
if [ "$TARGET" = "all" ]; then
  tail -n 80 -f .logs/*.log
else
  tail -n 120 -f ".logs/${TARGET}.log"
fi
