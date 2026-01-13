#!/usr/bin/env bash
set -euo pipefail

AIRFLOW_URL="${AIRFLOW_URL:-https://nginx}"
USERNAME="${USERNAME:-admin}"
PASSWORD="${PASSWORD:-admin}"
TOKEN_FILE="./airflow_tokens.json"

login() {
  curl -s -k -o "$TOKEN_FILE" \
    -X POST "${AIRFLOW_URL}/auth/token" \
    -H "accept: application/json" \
    -H "Content-Type: application/json" \
    -d "{\"username\":\"$USERNAME\",\"password\":\"$PASSWORD\"}"
}

refresh_token() {
  REFRESH=$(jq -r '.refresh_token // empty' "$TOKEN_FILE")
  if [ -z "$REFRESH" ]; then
    login
  else
    curl -s -k -o "$TOKEN_FILE" \
      -X POST "${AIRFLOW_URL}/auth/token/refresh" \
      -H "accept: application/json" \
      -H "Content-Type: application/json" \
      -d "{\"refresh_token\":\"$REFRESH\"}"
  fi
}

get_token() {
  [ -f "$TOKEN_FILE" ] || login
  jq -r '.access_token' "$TOKEN_FILE"
}

call_api() {
  local endpoint="$1"
  local method="${2:-GET}"
  local data="${3:-}"

  token=$(get_token)

  response=$(if [ -n "$data" ]; then
    curl -s -k -w "%{http_code}" -o /tmp/api.json \
      -X "$method" "${AIRFLOW_URL}${endpoint}" \
      -H "accept: application/json" \
      -H "Authorization: Bearer $token" \
      -H "Content-Type: application/json" \
      -d "$data"
  else
    curl -s -k -w "%{http_code}" -o /tmp/api.json \
      -X "$method" "${AIRFLOW_URL}${endpoint}" \
      -H "accept: application/json" \
      -H "Authorization: Bearer $token"
  fi)

  http_code="${response: -3}"

  if [ "$http_code" = "401" ]; then
    refresh_token
    call_api "$endpoint" "$method" "$data"
  else
    cat /tmp/api.json | jq .
  fi
}

main() {
  endpoint="${1:-/api/v2/dags}"
  method="${2:-GET}"
  data="${3:-}"
  call_api "$endpoint" "$method" "$data"
}

main "$@"
