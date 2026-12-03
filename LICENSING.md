# LastState — Licensing

> **TL;DR:** Edge stack (Latch, Protocol, Relay, Simulator) is **Apache-2.0**. `trace` is **AGPL-3.0**. Self-hosting Trace as SaaS without releasing source requires a commercial license.

## Matrix

| Repository | License | Commercial use | SaaS without source offer | Private fork |
|---|---|---|---|---|
| `latch` `latch/LICENSE` | Apache-2.0 | Yes | Yes | Yes |
| `protocol` | Apache-2.0 | Yes | Yes | Yes |
| `relay` | Apache-2.0 | Yes | Yes | Yes |
| `simulator` | Apache-2.0 | Yes | Yes | Yes |
| `trace` `trace/LICENSE` | AGPL-3.0 | Yes, with network source offer | **No** — AGPL §13 triggered | No, without offer |
| `billing-service` | Proprietary | Under LastState EULA | Via LastState only | No |
| `website` | Proprietary | — | — | — |

## What AGPL-3.0 means for Trace

From `trace/README.md:147` and `trace/LICENSE`:

* You may run a **modified** Trace internally and keep changes private (no distribution).
* If you **offer Trace over a network** (SaaS, internal portal, managed offering), AGPL §13 requires you to offer **Corresponding Source** (including your modifications) to every network user under AGPL-3.0.
* Edge components stay Apache-2.0 intentionally — buying/serving Trace does not relicense Latch/Relay/Protocol.

## Options to operate Trace as closed SaaS

1. **AGPL compliance** — host Trace and publish your fork's source (e.g. `github.com/your-org/trace`) with build instructions; keep NOTICE.
2. **Commercial license** — contact LastState for a commercial Trace license that waives AGPL §13. See `COMMERCIAL_LICENSE.md`.
3. **Local mode is not a loophole** — `TRACE_DEPLOYMENT=local` (`trace/README.md:24`) only disables quotas/auth for self-host single-tenant dev; it does NOT change the license.

## Policy for contributors

* All contributions to `trace` are inbound AGPL-3.0 (CLA not required for external PRs unless you need dual-licensing).
* If you contribute to `latch`/`protocol`/`relay`, you must certify `Signed-off-by` / DCO and Apache-2.0.

## Contact

Licensing questions: `licensing@laststate.io` (or open an issue in `trace` with label `licensing`).
See also `trace/SECURITY.md`, `latch/SECURITY.md`, `latch/docs/assurance.md`.
