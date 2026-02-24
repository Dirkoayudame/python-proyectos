#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
docker compose up -d --build
echo "Node suite running: http://localhost:8080"
echo "Try: /01/health, /04/products, /08/"
