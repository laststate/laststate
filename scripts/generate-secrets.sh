#!/usr/bin/env bash
# Create .env from .env.example and fill in LOCAL random secrets only.
# Provider keys (Stripe, Mercado Pago, Coinbase, NOWPayments) and BILLING_ORG_ID
# are left as placeholders for you to set. Prints nothing secret.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
ENV="$ROOT/.env"
EXAMPLE="$ROOT/.env.example"

if [[ -e "$ENV" ]]; then
  echo ".env already exists at $ENV; refusing to overwrite. Edit it manually." >&2
  exit 1
fi
cp "$EXAMPLE" "$ENV"

rand_hex() { openssl rand -hex "$1"; }

pg_pass="$(rand_hex 24)"
bootstrap="lst_ingest_$(rand_hex 24)"

# set key=value in .env without printing the value
set_kv() {
  local key="$1" val="$2"
  if grep -qE "^${key}=" "$ENV"; then
    # replace in place; safe for our generated tokens (no / or &)
    sed -i.bak -E "s|^${key}=.*|${key}=${val}|" "$ENV" && rm -f "$ENV.bak"
  else
    printf '%s=%s\n' "$key" "$val" >>"$ENV"
  fi
}

set_kv POSTGRES_PASSWORD "$pg_pass"
set_kv MINIO_ROOT_PASSWORD "$(rand_hex 18)"
set_kv TRACE_SECRETS_KEY "$(rand_hex 32)"
set_kv TRACE_JWT_SECRET "$(rand_hex 32)"
set_kv TRACE_ADMIN_PASSWORD "$(rand_hex 18)"
set_kv TRACE_S3_SECRET_KEY "$(rand_hex 18)"
set_kv TRACE_BOOTSTRAP_TOKEN "$bootstrap"
# Relay -> Trace must use the same token Trace was bootstrapped with.
set_kv LASTSTATE_COMPANY_TOKEN "$bootstrap"
set_kv LASTSTATE_INGEST_TOKEN "$(rand_hex 24)"
set_kv LASTSTATE_ADMIN_TOKEN "$(rand_hex 24)"
set_kv BILLING_API_KEY "$(rand_hex 24)"
set_kv TRACE_BILLING_HMAC_SECRET "$(rand_hex 32)"
set_kv GF_SECURITY_ADMIN_PASSWORD "$(rand_hex 18)"

echo "Wrote $ENV with generated local secrets. Review provider keys before starting billing."
