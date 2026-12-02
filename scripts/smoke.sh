#!/usr/bin/env bash
# Smoke-test the one-command stack. Usage: bash scripts/smoke.sh
set -u
pass=0; fail=0
check() { # $1 name $2 url $3 expected-substring(optional)
  if ! out=$(curl -fsSk --max-time 5 "$2"); then
    echo "FAIL $1 ($2 unavailable or returned an HTTP error)"
    fail=$((fail+1))
    return
  fi
  if [ -z "$out" ]; then echo "FAIL $1 (empty response)"; fail=$((fail+1)); return; fi
  if [ -n "${3:-}" ] && ! printf '%s' "$out" | grep -q "$3"; then
    echo "FAIL $1 (unexpected body)"; fail=$((fail+1)); return
  fi
  echo "OK   $1"; pass=$((pass+1))
}
check_counter() { # $1 name $2 metrics URL $3 metric name
  if ! out=$(curl -fsSk --max-time 5 "$2"); then
    echo "FAIL $1 ($2 unavailable or returned an HTTP error)"
    fail=$((fail+1))
    return
  fi
  if ! printf '%s\n' "$out" | awk -v metric="$3" \
    '$1 == metric || index($1, metric "{") == 1 { if ($2 > 0) found=1 } END { exit !found }'; then
    echo "FAIL $1 ($3 has not recorded an event)"
    fail=$((fail+1))
    return
  fi
  echo "OK   $1"
  pass=$((pass+1))
}
check "trace-ui"        "http://localhost:8080/" ""
# The admin API only routes /v1/*; "/" is admin-token protected and answers 401.
# /v1/health is the unauthenticated liveness route.
check "relay-admin"     "http://localhost:8383/v1/health" ""
check "grafana"         "http://localhost:3001/api/health" "ok"
check "prometheus"      "http://localhost:9090/-/healthy" "Prometheus"
check "relay-metrics"   "http://localhost:9467/metrics" ""
check "simulator-metrics" "http://localhost:9468/metrics" ""
# trace_ingest_total counts HTTP requests and increments before auth and
# validation, so it also counts rejected deliveries. Assert on the accepted
# counter: it only moves when an envelope was really accepted.
check_counter "trace-ingest" "http://localhost:8080/metrics" "trace_ingest_accepted_total"
echo "--- $pass ok, $fail failed ---"
[ "$fail" -eq 0 ]
