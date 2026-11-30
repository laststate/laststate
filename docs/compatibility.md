# Compatibility matrix

Public contract between the shipped products and the LEP wire versions.
This is the buyer-facing answer to "which versions work together?".

## Product contract (2026-11-29)

| Product | Version in tree | LEP wire | Status | Notes |
|---------|-----------------|----------|--------|-------|
| **Latch** | `1.0.0` (`CMakeLists.txt` / `project(... VERSION 1.0.0)`) | **v1** only (`LS_LEP_CURRENT_VERSION = 1`) | **stable — the product contract** | Golden vectors and the redteam suite exercise v1. |
| **LEP** | `2.0.0` (`protocol/VERSION`) | v1 (supported) + v2 (reference) | v1 = product; v2 = **experimental, not a product** | v2 is frozen as a *reference* contract, not shipped by any product. |
| **Relay** | `0.5.0` (last released, `CHANGELOG.md`) | consumes v1 from Latch | 0.x — pilot gateway | No released 1.0 yet. |
| **Trace** | `0.9.0` / `0.10.0` (see `CHANGELOG.md`) | consumes v1 via Relay | 0.x — pilot cloud/self-host | No released 1.0 yet. |
| **CLI / Simulator** | 0.x | emit/consume v1 | tooling | Not a compatibility boundary. |

## Rules

1. **v1 is the product contract until a paying customer requires v2.** All
   shipped products use v1. v2 stays frozen as a reference in `protocol/` and
   is not promoted to product status here without an ADR + a release gate.
2. Unknown wire **versions** are rejected. Unknown **TLV types** are skipped by
   length. Unknown **flag bits** are rejected (see `protocol/spec/compatibility.md`).
3. v1 and v2 derive different HKDF keys, so they are **not** interoperable by
   construction — this is intentional, not a migration path. A gateway must not
   silently translate between them.
4. Version numbers in this table are read from the checked-in version sources
   named in the table. Update this file in the same change that bumps any of them.

## Known drift (tracked, not yet reconciled)

- `protocol/spec/compatibility.md` currently says v2 is "the default for new
  producers", but no producer in this tree emits v2. This document is the
  authority for what ships; the protocol spec text needs reconciliation in a
  separate spec change. Do not treat the two as agreeing today.
- `protocol/FREEZE.md` states LEP is a reference contract and Relay/Trace are
  not SKUs. The commercial SKU tree now lives in `docs/POSITIONING.md`; that
  statement is being superseded there.
