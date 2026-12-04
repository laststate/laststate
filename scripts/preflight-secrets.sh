#!/usr/bin/env bash
# Fail if required full-stack secrets are missing or still placeholders.
# Does not print secret values.
set -euo pipefail
ENV="${1:-.env}"
[[ -f "$ENV" ]] || { echo ".env not found: $ENV" >&2; exit 1; }

required=(
  POSTGRES_PASSWORD
  MINIO_ROOT_PASSWORD
  TRACE_SECRETS_KEY
  TRACE_S3_SECRET_KEY
  LASTSTATE_INGEST_TOKEN
  LASTSTATE_ADMIN_TOKEN
  LASTSTATE_COMPANY_TOKEN
  GF_SECURITY_ADMIN_PASSWORD
)
missing=()
while IFS= read -r line; do
  [[ "$line" =~ ^[A-Za-z_][A-Za-z0-9_]*= ]] || continue
  key="${line%%=*}"
  val="${line#*=}"
  for k in "${required[@]}"; do
    if [[ "$key" == "$k" ]]; then
      if [[ -z "$val" || "$val" == REPLACE_ME* || "$val" == *changeme* || "$val" == *dev_default* ]]; then
        missing+=("$key")
      fi
    fi
  done
done < <(grep -v '^#' "$ENV" | sed 's/\r$//')

# keys absent entirely are also missing
for k in "${required[@]}"; do
  if ! grep -qE "^${k}=" "$ENV"; then
    missing+=("$k")
  fi
done

if ((${#missing[@]})); then
  printf 'preflight-secrets: missing or empty required secret(s): %s\n' "$(printf '%s ' "${missing[@]}" | sort -u)" >&2
  exit 1
fi
echo "preflight-secrets: ok"
