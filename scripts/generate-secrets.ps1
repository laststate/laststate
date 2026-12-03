# Create .env from .env.example and fill in LOCAL random secrets only.
# Provider keys (Stripe, Mercado Pago, Coinbase, NOWPayments) and BILLING_ORG_ID
# are left as placeholders for you to set. Prints nothing secret.
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
$Env = Join-Path $Root ".env"
$Example = Join-Path $Root ".env.example"

if (Test-Path $Env) {
    throw ".env already exists at $Env; refusing to overwrite. Edit it manually."
}
Copy-Item $Example $Env

function New-Hex { param([int]$n) $b = New-Object byte[] $n; [System.Security.Cryptography.RandomNumberGenerator]::Fill($b); return ($b | ForEach-Object { $_.ToString("x2") }) -join "" }

$pgPass = New-Hex 24
$bootstrap = "lst_ingest_" + (New-Hex 24)
$set = @{
    POSTGRES_PASSWORD       = $pgPass
    MINIO_ROOT_PASSWORD     = New-Hex 18
    TRACE_SECRETS_KEY       = New-Hex 32
    TRACE_JWT_SECRET        = New-Hex 32
    TRACE_ADMIN_PASSWORD    = New-Hex 18
    TRACE_S3_SECRET_KEY     = New-Hex 18
    TRACE_BOOTSTRAP_TOKEN   = $bootstrap
    LASTSTATE_COMPANY_TOKEN = $bootstrap
    LASTSTATE_INGEST_TOKEN  = New-Hex 24
    LASTSTATE_ADMIN_TOKEN   = New-Hex 24
    BILLING_API_KEY         = New-Hex 24
    TRACE_BILLING_HMAC_SECRET = New-Hex 32
    GF_SECURITY_ADMIN_PASSWORD = New-Hex 18
}

$content = Get-Content $Env -Raw
foreach ($k in $set.Keys) {
    $v = $set[$k]
    $pattern = "(?m)^" + [regex]::Escape($k) + "=.*$"
    if ($content -match $pattern) {
        $content = [regex]::Replace($content, $pattern, "$k=$v")
    }
    else {
        $content += "`n$k=$v"
    }
}
Set-Content -Path $Env -Value $content -NoNewline
Write-Output "Wrote $Env with generated local secrets. Review provider keys before starting billing."
