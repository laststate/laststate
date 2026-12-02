# Smoke-test the one-command stack. Usage: pwsh -File scripts/smoke.ps1
$checks = @(
  @{ Name = "trace-ui";          Url = "http://localhost:8080/" },
  # The admin API only routes /v1/*; "/" is admin-token protected and answers 401.
  # /v1/health is the unauthenticated liveness route.
  @{ Name = "relay-admin";       Url = "http://localhost:8383/v1/health" },
  @{ Name = "grafana";           Url = "http://localhost:3001/api/health"; Expect = "ok" },
  @{ Name = "prometheus";        Url = "http://localhost:9090/-/healthy"; Expect = "Prometheus" },
  @{ Name = "relay-metrics";     Url = "http://localhost:9467/metrics" },
  @{ Name = "simulator-metrics"; Url = "http://localhost:9468/metrics" }
)
$counters = @(
  # trace_ingest_total counts HTTP requests and increments before auth and
  # validation, so it also counts rejected deliveries. Assert on the accepted
  # counter: it only moves when an envelope was really accepted.
  @{ Name = "trace-ingest"; Url = "http://localhost:8080/metrics"; Metric = "trace_ingest_accepted_total" }
)
$pass = 0; $fail = 0
foreach ($c in $checks) {
  try {
    $r = Invoke-WebRequest -Uri $c.Url -TimeoutSec 5 -UseBasicParsing
    if ($c.ContainsKey("Expect") -and $r.Content -notmatch [regex]::Escape($c.Expect)) {
      Write-Output "FAIL $($c.Name) ($($c.Url)): unexpected body"
      $fail++
      continue
    }
    Write-Output "OK   $($c.Name) ($($r.StatusCode))"
    $pass++
  } catch {
    Write-Output "FAIL $($c.Name) ($($c.Url)): $($_.Exception.Message)"
    $fail++
  }
}
foreach ($c in $counters) {
  try {
    $r = Invoke-WebRequest -Uri $c.Url -TimeoutSec 5 -UseBasicParsing
    $pattern = "(?m)^$([regex]::Escape($c.Metric))(\{[^}]*\})?\s+([0-9.eE+-]+)\s*$"
    $m = [regex]::Match($r.Content, $pattern)
    if (-not $m.Success -or [double]$m.Groups[2].Value -le 0) {
      Write-Output "FAIL $($c.Name) ($($c.Metric) has not recorded an event)"
      $fail++
      continue
    }
    Write-Output "OK   $($c.Name)"
    $pass++
  } catch {
    Write-Output "FAIL $($c.Name) ($($c.Url)): $($_.Exception.Message)"
    $fail++
  }
}
Write-Output "--- $pass ok, $fail failed ---"
if ($fail -gt 0) { exit 1 }
