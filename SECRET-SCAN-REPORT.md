# Secret Scan Report

Local secret scan. Nothing was pushed. No secrets are printed.

## Tool

- `gitleaks` v8.30.1 (`gitleaks detect --no-git`).
- Repository scanned in working tree (committed content is what matters).

## Result

```
scanned ~148.8 KB
no leaks found
```

- `gitleaks` exit code `0`.
- No real secrets in tracked files.

## Notes / honest exceptions

- `.env.example` contains **placeholder** names (`REPLACE_ME`, empty, `dev_default`)
  — not secrets. `.env` is gitignored; no `.env` committed.
- `.github/workflows/stack-smoke.yml` uses **CI-only fake** values
  (`ci-test-postgres-password`, `ci-test-minio-password`, `ci-test-*-token`,
  `ci-test-grafana-password`, etc.) explicitly labeled
  "CI-only fake values... Never use these in a real deploy; no real credentials
  belong here." Not real secrets.
- `scripts/generate-secrets.sh` **generates** local random secrets into a
  gitignored `.env`; it prints no secret values. `scripts/preflight-secrets.sh`
  verifies required secrets are non-empty and not placeholders without printing
  values. A prior gitleaks `generic-api-key` false positive on the literal
  string `missing/placeholder` was removed by rewording output; no allowlist was
  added; no gate lowered.
- `docs/`, `relay-config.yaml`, `docker-compose*.yml` reference env var names /
  `${VAR:?...}` interpolation; no literal secrets.
- No committed binaries; no `.pem`/`.key`/`.p12`/`.pfx`; see `.gitignore`.

## Continuous

`.github/workflows/secret-scan.yml` runs pinned `gitleaks/gitleaks-action`
(`contents: read`, `persist-credentials: false`, `fetch-depth: 0`) on push/PR.
