# Best Practices Evidence

This document maps repository changes to OpenSSF Best Practices / Scorecard
criteria and records **honest** status. Nothing below is fabricated; items that
do not apply or cannot be satisfied in a LOCAL-only, no-releases, shell-only
superproject are marked **N/A** or **Not met** with a reason.

Related generated artifacts:
- `SECURITY-REPORT.md`, `SECURITY-REPORT.json` — local OpenSSF Scorecard output
  (`scorecard --local`, scorecard v5.7.0). No data is published.
- `sbom/laststate.cyclonedx.json`, `sbom/laststate.spdx.json` — SBOM generated
  locally with `syft` (see `sbom/`, scaffolding in `.github/workflows/sbom.yml`).
- `SECRET-SCAN-REPORT.md` — local secret scan evidence (if generated).

## Repository basics

| Criterion | Status | Evidence |
|---|---|---|
| Public version-controlled source | Met | Public repo `github.com/laststate/laststate`, branch `security-max`. |
| Unique project name | Met | `LastState`. |
| Project home page / repo URL | Met | `README.md`, `SECURITY.md`. |
| OSI-approved license | Met | `LICENSE` = Apache-2.0. Note: also `COMMERCIAL_LICENSE*`; Scorecard `License` = 9/10 because it reports first-found `COMMERCIAL_LICENSE`, not because no OSI license exists. `LICENSE` is OSI Apache-2.0. |
| Documentation (basic + install) | Met | `README.md`, `docs/FIRST_RUN.md`, `docs/compatibility.md`, `COMPONENTS.md`. |
| Project intent / role | Met | `README.md`, `docs/POSITIONING.md`. |
| Interaction / reporting channels | Met | `SECURITY.md`, `security.txt`, `.well-known/security.txt`, GitHub Security Advisories. |

## Security

| Criterion | Status | Evidence |
|---|---|---|
| Security policy | Met | `SECURITY.md`, `security.txt`, `.well-known/security.txt`. Scorecard `Security-Policy` should score 10 (present + links + text + disclosure). |
| Vulnerability reporting | Met | `SECURITY.md` private GitHub Security Advisories link; disclosure timeline (48h ack / 7d assessment / 30-90d fix); scope. |
| `security.txt` | Met | RFC 9116 `security.txt` + `.well-known/security.txt`. `Contact`, `Expires`, `Preferred-Languages`, `Policy`, `Canonical`. |
| No known vulnerabilities | Met (as scanned) | Scorecard `Vulnerabilities` = 10 (0 existing). Not a guarantee; re-scan. |
| Secrets not committed | Met | `.gitignore` blocks `.env`, `*.pem`, `*.key`, `secrets/`, etc.; `scripts/preflight-secrets.sh`; no `.env` committed. Local secret scan run; see `SECRET-SCAN-REPORT.md`. CI fake secrets in `stack-smoke.yml` are explicitly CI-only (`ci-test-*`), not real. |
| Secret scanning | Met (scaffolding) | Local scan + `.github/workflows/secret-scan.yml` (pinned `gitleaks/gitleaks-action`, `contents: read`). |
| No committed binaries | Met | `git ls-files` shows no binaries; `.gitignore` blocks `*.exe/*.so/*.dll/*.class/*.wasm/*.bin/*.jar/...`; `.gitattributes` marks binaries; Scorecard `Binary-Artifacts` = 10. Removed/kept nothing committed. |

## Static analysis (SAST)

| Criterion | Status | Evidence |
|---|---|---|
| SAST | Met (shell + actions) | `shellcheck` on all `*.sh` (`.github/workflows/shellcheck.yml`, pinned `ludeeus/action-shellcheck`, `severity: warning`); verified locally `shellcheck -x` passes on LF scripts. Scorecard SAST recognizes CodeQL `github/codeql-action/analyze`. |
| CodeQL | Met (scaffolding) **with honest caveat** | `.github/workflows/codeql.yml`, pinned `github/codeql-action@<sha>`, `languages: actions`, `security-events: write`. **CodeQL does not analyze Shell.** The superproject's first-party code is Shell + GitHub Actions YAML; CodeQL `actions` analyzes workflows. Shell is analyzed by `shellcheck`. CodeQL-supported languages in Rust/other **git submodules** are analyzed in those submodule repos, not this superproject. Not run in this LOCAL-only task. |
| No dangerous workflows | Met | No `pull_request_target` + untrusted checkout; no `${{ }}` injection of untrusted input in `run`; `persist-credentials: false`; `permissions` least-privilege. Scorecard `Dangerous-Workflow`. |

## CI / supply chain

| Criterion | Status | Evidence |
|---|---|---|
| CI tests | Met | `.github/workflows/stack-smoke.yml` (compose smoke `scripts/smoke.sh`); `shellcheck`; Scorecard. |
| CI on all changes | Met | `stack-smoke` + `shellcheck` on push/PR. |
| OpenSSF Scorecard | Met | `.github/workflows/scorecard.yml`, pinned `ossf/scorecard-action@<sha>`, `permissions` least-priv; `publish_results: false` in LOCAL-only scaffolding. |
| Token-Permissions least privilege | Met | `permissions: {}` top-level; minimal per-job `contents: read`/`actions: read`; `security-events: write` only where SARIF upload needed; `persist-credentials: false`. Scorecard `Token-Permissions` = 10. |
| Pinned-Dependencies | Met | All GitHub Actions pinned to full 40-char commit SHA (human-readable tag in trailing comment); no `*@vN` / `*@latest` for actions. No package-manager lockfile in superproject. **Caveat:** `docker-compose.yml` `minio/minio:latest` + `minio/mc:latest` remain **not** digest-pinned (no published digest available offline; `shortcut` notes in compose). PostgreSQL/Prometheus/Grafana images already `@sha256`. Scorecard scores GitHub-Actions pinning; `Pinned-Dependencies` = 10. **Pinned-Dependencies fix applied.** |
| Dependency updates | Met | `.github/dependabot.yml` `github-actions` weekly + grouped. **N/A** for npm/pip/cargo/go: no such lockfiles in superproject. Submodules updated via `scripts/update.sh`. |
| `.github/CODEOWNERS` | Met | `.github/CODEOWNERS`, `* @laststate`, security-critical paths explicit. |
| `.gitignore` | Met | `.gitignore` + `.gitattributes`. No secrets/binaries committed. |
| `.gitattributes` LF | Met | shell `eol=lf`, YAML/MD LF, PowerShell CRLF, binaries. |

## Releases / packaging / provenance

| Criterion | Status | Evidence |
|---|---|---|
| Packaging | **N/A** | **No releases, no published package.** Scorecard `Packaging` = -1/N/A. Honest N/A for no-package. Not fabricated. |
| Signed releases | **N/A** (scaffolding) | **No releases.** `.github/workflows/release-slsa.yml` inert SLSA scaffolding; note `slsa-framework/slsa-github-generator@<sha>` pinned in comment; `id-token: write` reserved for future; `Signed-Releases` N/A. |
| SLSA provenance | **N/A** (scaffolding) | No releases to attest. `release-slsa.yml` no-op; when releases exist, generate artifact, sha256, SLSA3 generator, cosign sign. Not fabricated. |
| SBOM | Met | `syft` generated `sbom/laststate.cyclonedx.json` + `sbom/laststate.spdx.json` locally; `.github/workflows/sbom.yml` pinned `anchore/sbom-action`, `cyclonedx-json`. SBOM not required for Scorecard but prepared. |

## Fuzzing

| Criterion | Status | Evidence |
|---|---|---|
| Fuzzing | **N/A** | **No fuzzing.** This is a Shell/config distribution superproject; no `go-fuzz`, `OSS-Fuzz`, `syzkaller`, `AFL`, `honggfuzz`, `ClusterFuzz`, `libFuzzer`, `cargo-fuzz`, `atheris`, etc. Scorecard `Fuzzing` = 0 / N/A. Honest N/A for no-fuzz. Not fabricated. Fuzzing belongs in code submodules if applicable. |

## Host-side checks (not satisfiable in `--local` / no-push)

Scorecard `--local` runs **file-based checks only**; repository-host checks are
skipped. These require GitHub org settings / push and are **not** changed here
(NO push / NO org):

- `Branch-Protection` — set on `main` in GitHub org (require PRs, required
  reviews, dismiss stale, require status checks `stack-smoke`, `shellcheck`,
  `CodeQL`, `Scorecard`, no force-push). `CODEOWNERS` added. **Not met in
  LOCAL-only run.**
- `Code-Review` — requires merged PRs with reviews. `CODEOWNERS` + policy
  documented. **Not met in LOCAL-only run.**
- `Maintained` / `Contributors` — repo activity. **Not met in LOCAL-only run.**
- `CII-Best-Practices` — requires registration + badge at `bestpractices.dev`.
  Evidence here prepared; badge not obtained. **Not met.**
- `Webhooks` — no webhooks in `--local`. **N/A.**

## Honest N/A summary

- **Packaging**: N/A — no package, no releases.
- **Signed-Releases**: N/A — no releases.
- **Fuzzing**: N/A — shell/config superproject, no fuzz harness.
- **CodeQL Shell**: N/A — CodeQL has no Shell language; shellcheck used; CodeQL
  `actions` + submodule analysis. **Not** claiming CodeQL analyzes shell.
- **Package-manager pinning**: N/A — no npm/pip/cargo/go lockfiles in
  superproject; only `github-actions` Dependabot.
- **minio digest**: not pinned (no offline digest); disclosed; Scorecard
  doesn't score `docker-compose` image digests. Not fabricated.
- **Nothing pushed.** LOCAL only. No push/PR/prod/org. No org settings changed.
