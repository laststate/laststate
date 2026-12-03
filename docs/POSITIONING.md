# LastState — positioning and SKU tree

**Decision 2026-11-30 (approved in this run).** This is the authoritative source
of the commercial tree. It replaces the old wording in `protocol/FREEZE.md` that
said Relay/Trace are "reference, not SKUs".

## One-liner

> Verifiable, vendor-neutral black box for embedded fleets — from the HardFault
> to the line of code, offline or in the cloud.

## ICP

Regulated and/or offline fleets: drones/BVLOS, energy, industrial, medical.
Buyer: a firmware or reliability lead who needs **verifiable evidence** and
cannot rely on a single vendor.

## SKU tree

| SKU | Model | Role | License |
|-----|-------|------|---------|
| **Latch** | open funnel, free forever | on-device capture runtime | Apache-2.0 |
| **Relay** | open funnel, free forever | gateway / durable spool | Apache-2.0 |
| **LEP** | open standard | wire contract between device, gateway, and cloud | open specification |
| **CLI** | open funnel, free forever | developer tool | Apache-2.0 |
| **Simulator** | open funnel, free forever | hardware-free evaluation | Apache-2.0 |
| **Trace Cloud** | **revenue product** | managed, multi-tenant backend, SSO, retention | managed (contract) |
| **Trace EE self-host** | **paid commercial license** | same enterprise features, on-prem | commercial license (avoids AGPL) |
| **Services** | initial revenue | bring-up, HIL, redteam, pilots | rate card per engagement |

**Explicit consequences:**

- LEP is an **ecosystem moat**, not a SKU. The protocol is not billed.
- Relay and Trace **are products**, not just reference implementations.
- The open funnel (Latch/Relay/LEP/CLI/Simulator) is free **forever**:
  it's the public commitment against rug-pulls (see risk M3).
- CE (AGPL) stays self-hostable; enterprise features (SSO/SAML/OIDC,
  audit log, retention, multitenancy, quotas) are the paid boundary — see
  `O5` in the internal ledger for the license gate.
- Services come in early because they require neither product 1.0 nor scale.

## Price (anchor)

- Public catalog source: `billing-service/docs/PRICING.md`. Managed Trace
  is **$499 (Pilot) / $1,999 (Fleet) / $7,999 (Enterprise) per month**; keep
  the site, `llms.txt`, Trace API and billing-service reading one source.
- Free tier: open funnel, no admission quota on local CE.
- Trace EE / managed operations can also be quoted per contract.
- Services: public rate card.

**Unit-economics advantage to quantify:** the LEP envelope is compact, so
storage/ingest cost per failure is lower than a heavy coredump. Publish the
number once real measurement exists (not an estimate).

## Trust message

Don't compete on "generic observability" (Nordic/Memfault). Compete on
**neutrality + verifiable evidence**: open protocol, self-host, export,
escrow, and LTS. This also answers the vendor-viability risk (e.g. IoT Core).

---

_Note: `laststate/README.md` had uncommitted local changes at the time
of this decision; full propagation of the text to that file is pending
until the WIP is committed. All other docs were already updated._
