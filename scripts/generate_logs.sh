#!/usr/bin/env bash
set -euo pipefail

# Resolve project root so the script works regardless of where it is invoked from
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
LOG_DIR="$PROJECT_ROOT/logs"
LOG_FILE="$LOG_DIR/access.log"

# Number of log entries to generate per run (defaults to 10 if no argument is passed)
COUNT="${1:-10}"

mkdir -p "$LOG_DIR"

ENDPOINTS=(
  "/api/v1/users"
  "/api/v1/orders"
  "/api/v1/products"
  "/api/v1/auth/login"
  "/api/v1/payments/checkout"
  "/health"
)

METHODS=("GET" "GET" "GET" "POST" "PUT" "DELETE")
STATUS_CODES=(200 200 200 200 201 204 400 401 404 500 503)

for ((i = 1; i <= COUNT; i++)); do
  TIMESTAMP=$(date -u +"%Y-%m-%dT%H:%M:%SZ")
  METHOD=${METHODS[$RANDOM % ${#METHODS[@]}]}
  ENDPOINT=${ENDPOINTS[$RANDOM % ${#ENDPOINTS[@]}]}
  STATUS=${STATUS_CODES[$RANDOM % ${#STATUS_CODES[@]}]}

  # Simulate realistic latency: slower response times for 5xx errors
  if [[ "$STATUS" -ge 500 ]]; then
    RESPONSE_TIME=$((RANDOM % 1500 + 500))
  else
    RESPONSE_TIME=$((RANDOM % 250 + 15))
  fi

  echo "$TIMESTAMP $METHOD $ENDPOINT $STATUS ${RESPONSE_TIME}ms" >> "$LOG_FILE"
done

echo "Appended $COUNT log entries to $LOG_FILE"

