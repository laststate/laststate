# Security Policy

## Supported Versions

Security fixes are applied to the current `main` branch. There is no LTS
branch, and there are no published releases yet; track `main`.

| Version | Supported |
| ------- | --------- |
| `main`  | ✅        |
| other   | ❌        |

## Reporting a Vulnerability

Please do not open a public issue for security vulnerabilities.

Report privately through GitHub Security Advisories:
https://github.com/laststate/laststate/security/advisories/new

Include a description and impact, steps to reproduce (a minimal proof of
concept if possible), the affected component (`relay`, `trace`,
`billing-service`, `simulator`, or a script in this repository), and a suggested
fix if you have one.

## Disclosure Timeline

- Acknowledge receipt within **48 hours**.
- Provide an initial assessment within **7 days**.
- Ship a fix or mitigation within **30 days** for high/critical issues,
  **90 days** otherwise.
- Coordinate the public-disclosure date with the reporter; the default window
  is **90 days**.

## Scope

In scope:

- Shell scripts in this repository (`scripts/*.sh`, `init-multi-db.sh`, etc.).
- CI/workflow configuration in `.github/`.
- Secret handling, container/compose configuration, and pinned component
  revisions.

Out of scope:

- Vulnerabilities in component source should be reported to the upstream
  repository. This repository only pins revisions and assembles the stack.
- `billing-service` is a private submodule; report issues privately.
- No bug bounty is offered at this time.

## Secrets

Never commit secrets. `.env` is gitignored. Generate local secrets with
`scripts/generate-secrets.sh` and verify them with `scripts/preflight-secrets.sh`.
Rotate anything that may have been exposed.
