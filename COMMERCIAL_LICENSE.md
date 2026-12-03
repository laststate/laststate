# LastState — Commercial License (Trace)

> This document is a **summary of intent**, not legal advice. The binding terms are in the signed Order Form + Commercial License Agreement.

## 1. Purpose

`trace` is licensed under **AGPL-3.0** (`trace/LICENSE`). This file describes the **commercial alternative** for organizations that need to operate Trace as a closed-source SaaS without triggering AGPL §13 source-offer obligations.

No relicensing of the edge stack: `latch`, `protocol`, `relay`, `simulator` remain **Apache-2.0** regardless of which Trace license you choose.

## 2. Who needs a commercial license?

* You run a **modified** Trace and offer it over a network (multi-tenant SaaS, OEM appliance, managed on-prem) and **do not want** to publish your modifications.
* You need **warranty / indemnity / SLA** beyond AGPL's AS-IS.
* You need **private security fixes** before public disclosure.

If you run Trace unmodified internally or publish your fork under AGPL, you do NOT need this license.

## 3. What the commercial license grants

* Non-exclusive, non-transferable right to run, modify, and sublicense **Trace** as part of your product/service **without AGPL §13** obligations.
* Includes commercial builds of `trace` Docker images, Helm chart `deploy/helm/trace/`, and enterprise connectors (`internal/billing`, `internal/saml`, `internal/oidc`).
* Does NOT grant rights to LastState trademarks or to relicense third-party dependencies outside Trace.

## 4. What it does NOT grant

* No rights to `billing-service` (proprietary, separate EULA).
* No right to sublicense LastState trademarks / brand assets in `trace/assets/brand/`.
* No patent grant beyond what is in Trace itself.

## 5. Pricing signal (non-binding)

Commercial Trace is sold per **device-seat + ingest volume**, aligned with `billing-service/docs/PRICING.md` (Free → Enterprise). Self-host `local` mode (`TRACE_DEPLOYMENT=local`) maps to the "everything unlocked" dev tier and is NOT commercial use.

Request a quote: `sales@laststate.io` with `TRACE_DEPLOYMENT=enterprise` expected scale.

## 6. How to request

1. Email `sales@laststate.io` with subject `[Commercial Trace]` + org + expected fleet (devices, events/s).
2. We issue an Order Form referencing this file + `LICENSING.md` matrix.
3. On signature, you receive a license key / entitlement flag consumed by `TRACE_DEPLOYMENT=enterprise` + `billing-service`.

## 7. Compliance note

Buying a commercial license does NOT retroactively cure past AGPL violations. Cure requires either (a) coming into AGPL compliance (publish source) or (b) executing a commercial agreement and ceasing the violating distribution until cure.

---
*Teams unsure which path to take: run through `LICENSING.md` decision tree first, then ask `licensing@laststate.io`.*
