#!/usr/bin/env bash

set -euo pipefail

cd "$(dirname "$0")"

BASE_URL="http://localhost"
PRODUCT_NAME="Test NovaCart $(date +%s)"

success() {
    echo "[OK] $1"
}

fail() {
    echo "[ERROR] $1"
    exit 1
}

cleanup() {
    docker compose down
}

trap cleanup EXIT

echo "========================================"
echo "       NovaCart - Integration Tests"
echo "========================================"

echo "[1/8] Starting Docker services..."

docker compose up -d --build --wait --wait-timeout 120

success "Docker services started"

echo "[2/8] Testing homepage..."

curl -fsS "$BASE_URL/" > /dev/null

success "Homepage is available"

echo "[3/8] Testing health endpoint..."

curl -fsS "$BASE_URL/health" > /dev/null

success "Health endpoint is operational"

echo "[4/8] Creating a product..."

PRODUCT=$(curl -fsS \
    -X POST "$BASE_URL/products" \
    -H "Content-Type: application/json" \
    -d "{\"name\":\"$PRODUCT_NAME\",\"price\":29.99}")

echo "$PRODUCT"

success "Product created"

echo "[5/8] Testing Redis cache..."

FIRST_RESPONSE=$(curl -fsS "$BASE_URL/products")
SECOND_RESPONSE=$(curl -fsS "$BASE_URL/products")

echo "$FIRST_RESPONSE" | grep -Eq \
    '"source"[[:space:]]*:[[:space:]]*"database"' \
    || fail "Expected database response"

echo "$SECOND_RESPONSE" | grep -Eq \
    '"source"[[:space:]]*:[[:space:]]*"cache"' \
    || fail "Expected cache response"

echo "$SECOND_RESPONSE" | grep -Fq "$PRODUCT_NAME" \
    || fail "Product not found"

success "Database access and Redis cache validated"

echo "[6/8] Checking PostgreSQL..."

DB_RESULT=$(docker compose exec -T db sh -c \
    'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" \
    -Atc "SELECT name FROM products;"')

echo "$DB_RESULT" | grep -Fxq "$PRODUCT_NAME" \
    || fail "Product not found in PostgreSQL"

success "PostgreSQL write validated"

echo "[7/8] Testing data persistence..."

docker compose down

docker compose up -d --wait --wait-timeout 120

PERSISTED_PRODUCTS=$(curl -fsS "$BASE_URL/products")

echo "$PERSISTED_PRODUCTS" | grep -Fq "$PRODUCT_NAME" \
    || fail "Product lost after container recreation"

success "PostgreSQL persistence validated"

echo "[8/8] Checking service status..."

docker compose ps

echo "========================================"
echo "        ALL TESTS PASSED"
echo "========================================"