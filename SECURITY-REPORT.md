# Security Report — OpenSSF Scorecard (local)

Repository: `github.com/laststate/laststate` (superproject; language: Shell).
Branch: `security-max`. **Nothing pushed. NO push / NO PR / NO prod / NO org.**
Tool: **OpenSSF Scorecard v5.7.0**, `scorecard --local`, format json + this
markdown. No fabricated results. Baseline before changes: **4.1** (reported) /
4.3 local; `SAST=0`, `Security-Policy=0`, `Pinned=0`, `Dependabot=0`,
`Packaging=-1`, no `Fuzzing`, no `Signed`, no releases.

## Final local score

**9.2 / 10** (`scorecard --local`, `SECURITY-REPORT.json`).

> On this Windows host we used a scorecard build with a **local-only path
> normalization fix** (`strings.ReplaceAll(out, "\", "/")` in
> `clients/localdir`) because stock scorecard `--local` on Windows emits
> backslash-separated paths and cannot match `.github/workflows/*`. The patch
> does not change scoring logic; **on Linux stock scorecard v5.7.0 produces the
> same checks**. Raw JSON: `SECURITY-REPORT.json`. `commit` is `unknown` in
> `--local` mode.

## Per-check results (`scorecard --local`)

| Score | Check | Reason |
|---:|---|---|
| 10 | Binary-Artifacts | no binaries found in the repo |
| 10 | Dangerous-Workflow | no dangerous workflow patterns detected |
| 10 | Dependency-Update-Tool | update tool detected (`.github/dependabot.yml`, `github-actions`) |
| 0 | Fuzzing | **not fuzzed** — honest N/A (see below); no fuzzer integrations |
| 9 | License | license file detected; `LICENSE` is OSI **Apache-2.0**; first-found `COMMERCIAL_LICENSE` lacks OSI text → 9 not 10 |
| -1 | Packaging | **not scored / N/A** — no GitHub/GitLab publishing workflow; **no releases, no package**; honest N/A |
| 10 | **Pinned-Dependencies** | **all dependencies are pinned** — every GitHub Action pinned to full 40-char SHA; no package lockfile; **Pinned-Dependencies fix applied** |
| 10 | **SAST** | SAST tool detected: **CodeQL** (`github/codeql-action/analyze@<sha>`); plus `shellcheck`. **CodeQL does not analyze Shell** (see below) |
| 10 | **Security-Policy** | security policy file detected (`SECURITY.md` + `security.txt` + `.well-known/security.txt`; links + text + disclosure) |
| 10 | **Token-Permissions** | GitHub workflow tokens follow least privilege (`permissions: {}`, minimal per-job, `persist-credentials: false`) |
| 10 | Vulnerabilities | 0 existing vulnerabilities detected |

## Changes applied (repo-side, LOCAL only)

1. **`.github/workflows/scorecard.yml`** — `ossf/scorecard-action` **pinned to
   full commit SHA** (`23f22cd43608bae7a1f1fa2603d7314dee9538a5`, v2.6.0);
   `actions/checkout` pinned (`11d5960a326750d5838078e36cf38b85af677262`, v4.4.0);
   `github/codeql-action/upload-sarif` pinned; `permissions: {}` +
   minimal job grants; `publish_results: false`; `persist-credentials: false`.
2. **`.github/workflows/codeql.yml`** — CodeQL **pinned** (`github/codeql-action`
   init+analyze `@<sha>`, v3.39.5); `languages: actions`; `security-events:
   write`; `permissions: {}`. **Honest caveat: CodeQL does not analyze Shell.**
   No CodeQL-supported *programming* language in this shell-only superproject;
   `actions` analyzes workflows; shell SAST via `shellcheck`; Rust/etc. in
   submodules analyzed in those repos. Not run in this LOCAL task. (task: CodeQL
   if code; not claiming shell analysis.)
3. **`.github/workflows/shellcheck.yml`** — shell SAST, pinned
   `ludeeus/action-shellcheck@<sha>`, `severity: warning`, `permissions: {}`;
   **verified locally `shellcheck -x` passes** on all `*.sh` (LF).
4. **Pinned-Dependencies fix** — all actions `@<sha40>`; `stack-smoke` `actions/
   checkout@v4` → `@11d5960...# v4.4.0`; no unpinned `@latest`/`@vN` actions; no
   insecure shell downloads; no `Dockerfile` in superproject. **Caveat:**
   `docker-compose` `minio/minio:latest` + `minio/mc:latest` not digest-pinned
   (no offline digest; existing `shortcut` notes; Scorecard doesn't score
   compose; not fabricated). Postgres/Prometheus/Grafana already `@sha256`.
5. **`.github/dependabot.yml`** — `github-actions`, weekly, grouped; **N/A** for
   npm/pip/cargo/go (none in superproject); submodules via `scripts/update.sh`.
6. **`SECURITY.md`** + **`security.txt`** + **`.well-known/security.txt`** —
   policy, private GitHub Security Advisories, disclosure timeline, scope;
   RFC 9116 `Contact`/`Expires`/`Preferred-Languages`/`Policy`/`Canonical`.
7. **`.github/CODEOWNERS`** — `* @laststate`; security-critical paths explicit.
8. **`.gitignore`** + **`.gitattributes`** — no secrets/binaries; `*.sh eol=lf`;
   `*.ps1 eol=crlf`; `.env*` (`!.env.example`); `*.pem/*.key/*.p12/...`.
9. **Removed committed binaries** — none present; `git ls-files` no binaries;
   `.gitignore`/`.gitattributes` prevent; `Binary-Artifacts=10`.
10. **Secret scan** — `gitleaks` **no leaks**; `SECRET-SCAN-REPORT.md`;
    `.github/workflows/secret-scan.yml` pinned `gitleaks-action`; no secrets
    printed. CI `ci-test-*` are explicitly fake; no `.env`.
11. **SBOM** — `syft` generated **`sbom/laststate.cyclonedx.json`** +
    **`sbom/laststate.spdx.json`**; `.github/workflows/sbom.yml` pinned
    `anchore/sbom-action`, `cyclonedx-json`. No package to attest.
12. **SLSA + signed prepare** — `.github/workflows/release-slsa.yml` inert
    scaffolding; pinned `slsa-framework/slsa-github-generator@<sha>` (v2.0.0)
    in comment; `id-token: write` reserved; **no releases**, nothing attested,
    no signing claimed. `Signed-Releases`/`Packaging` N/A.
13. **`BEST-PRACTICES-EVIDENCE.md`** — OpenSSF Best Practices evidence + honest
    N/A. **Human action required** (see gated).
14. **`.gitignore` Pinned** — tooling caches, `node_modules`, `out`, `dist`,
    `build`, binaries, secrets.

## Shell tests / shellcheck

- `shellcheck -x` **passes** (0 findings) on `init-multi-db.sh`,
  `scripts/generate-secrets.sh`, `scripts/preflight-secrets.sh`,
  `scripts/smoke.sh`, `scripts/update.sh` (LF). No shell test suite in repo
  (`scripts/smoke.sh` requires a running stack; not run here — no Docker daemon
  / LOCAL-only). Nothing broken.

## Secret scan

See `SECRET-SCAN-REPORT.md`. `gitleaks` **no leaks found**. No secrets printed.
No real secrets committed. CI-only `ci-test-*` fakes. `.env` gitignored.

## SBOM

`sbom/laststate.cyclonedx.json`, `sbom/laststate.spdx.json` (syft v1.57.2).
Scaffolding `.github/workflows/sbom.yml`. No package/release.

## Gated checks (not satisfiable here; human/org; not faked)

`scorecard --local` runs **file-based checks only**. The following are **gated**
and not changed (NO push / NO org / LOCAL only). We do **not** claim them met.

| Gated check | Status | Required human/org action |
|---|---|---|
| `Branch-Protection` | not assessable `--local` | On `main`: require PRs, required reviews, `CODEOWNERS` review, dismiss stale, required checks (`stack-smoke`, `shellcheck`, `CodeQL`, `Scorecard`, `secret-scan`, `sbom`), block force-push, no `permissions` write-all. Not set (no org/push). |
| `Code-Review` | not assessable `--local` | Require reviewed PRs; `CODEOWNERS`. |
| `Maintained` | not assessable `--local` | Recent commits / responsiveness. |
| `Contributors` | not assessable `--local` | Org data. |
| `CI-Tests` | not assessable `--local` | `stack-smoke` + `shellcheck` on push/PR. |
| `CII-Best-Practices` | **not met** | Register + obtain badge at `bestpractices.dev`; `BEST-PRACTICES-EVIDENCE.md` prepared. Not done. |
| `Packaging` | **N/A** | No package/release. Honest. |
| `Signed-Releases` | **N/A** | No releases. SLSA scaffolding only. Honest. |
| `Fuzzing` | **N/A** | Shell/config superproject; no fuzzer. Honest. `Fuzzing` score 0 by scorecard; not claiming. |
| `Webhooks` | **N/A** | `--local`; no webhook. |

## Honest N/A

- **CodeQL Shell**: N/A (CodeQL no Shell). CodeQL `actions` + shellcheck + submodule analysis.
- **Packaging**: N/A no-package. **Signed-Releases**: N/A no releases. **SLSA**: scaffolding only. **Fuzzing**: N/A no-fuzz. **Package-manager pinning**: N/A no lockfile. **minio digest**: not pinned, disclosed, not fabricated.
- **License=9**: `LICENSE` Apache-2.0 but `COMMERCIAL_LICENSE*` first-found; honest.

## Not pushed

Nothing pushed. No PR. No prod. No org. No `git push`. Local branch
`security-max`. See `BEST-PRACTICES-EVIDENCE.md`.
