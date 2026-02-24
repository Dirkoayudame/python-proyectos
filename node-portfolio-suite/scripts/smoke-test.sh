#!/usr/bin/env bash
set -euo pipefail

BASE_URL="${1:-http://localhost:8080}"

check() {
  local name="$1"
  local url="$2"
  local expect="$3"

  echo "[check] $name -> $url"
  local body
  body=$(curl -fsS "$url")
  if [[ "$body" != *"$expect"* ]]; then
    echo "[fail] $name: expected to find '$expect'"
    echo "[body] $body"
    exit 1
  fi
  echo "[ok] $name"
}

check "CRUD health" "$BASE_URL/01/health" "ok"
check "Ecommerce products" "$BASE_URL/04/products" "["
check "GraphQL landing" "$BASE_URL/08/" "Apollo"

echo "All smoke checks passed against $BASE_URL"
