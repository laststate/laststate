# Security Policy

## Supported Versions

LastState is a fast-moving project. Security fixes are applied to the current
`main` branch. There is no long-term support (LTS) branch at this time; older
releases are not patched.

| Version | Supported |
| ------- | --------- |
| `main`  | ✅        |
| other   | ❌        |

There are currently no published releases (no tags). Nothing is "versioned"
for support; track `main`.

## Reporting a Vulnerability

**Please do not open a public issue for security vulnerabilities.**

Report privately via GitHub Security Advisories:
https://github.com/laststate/laststate/security/advisories/new

If you cannot use GitHub, contact the maintainers privately through the
repository's listed contact. Include:

- A description of the issue and its impact.
- Steps to reproduce (a minimal proof-of-concept if possible).
- Affected component(s): which submodule / script / service
  (`relay`, `trace`, `billing-service`, `simulator`, `scripts/*`, etc.).
- Your suggested fix, if any.

## Disclosure Timeline

We aim to:

- **Acknowledge** receipt within **48 hours**.
- **Provide an initial assessment** (severity, affected versions) within **7 days**.
- **Ship a fix or mitigation** within **30 days** for high/critical issues,
  **90 days** otherwise.
- **Coordinate disclosure**: we will agree on a public-disclosure date with the
  reporter; we ask reporters to give us a reasonable window (default **90 days**)
  before public disclosure.

## Scope

In scope:

- Shell scripts in this superproject (`scripts/*.sh`, `init-multi-db.sh`, etc.).
- CI/workflow configuration in `.github/`.
- Secret handling, container/compose configuration, and SBOM artifacts produced
  by this repository.

Out of scope / notes:

- Vulnerabilities in dependencies should be reported to the upstream project;
  we still want to know about them. This project does not run a package
  manager in the superproject.
- `billing-service` is a private git submodule; report issues privately.
- No bug bounty is offered at this time.

## Security Hardening References

- `SECURITY.md` (this file)
- `security.txt` and `.well-known/security.txt` (RFC 9116)
- `BEST-PRACTICES-EVIDENCE.md` (OpenSSF Best Practices evidence)
- `.github/workflows/scorecard.yml` (OpenSSF Scorecard)
- `.github/workflows/codeql.yml`, `.github/workflows/shellcheck.yml` (SAST)
- `.github/workflows/secret-scan.yml` (secret scanning)
- `.github/workflows/sbom.yml` (SBOM via syft)
- `.github/dependabot.yml` (dependency updates for GitHub Actions)
- `.github/CODEOWNERS`
- `SECURITY-REPORT.md` / `SECURITY-REPORT.json` (local Scorecard output)

## Secrets

Never commit secrets. `.env` is gitignored. Generate local secrets with
`scripts/generate-secrets.sh`; verify with `scripts/preflight-secrets.sh`.
Rotate any secret that may have been exposed.
