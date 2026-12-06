# Compatibility matrix

Public contract between the shipped products and the LEP wire versions.
This is the buyer-facing answer to "which versions work together?".

## Product contract (2026-12-06)

| Product | Version in tree | LEP wire | Status | Notes |
|---------|-----------------|----------|--------|-------|
| **Latch** | `2.0.0-rc.1` (`CMakeLists.txt` / `project(... VERSION 2.0.0)` + version string) | **v2** (`LS_LEP_CURRENT_VERSION = 2`) + **v1 read-only** | release candidate | v2 product wire; v1 decode-only for fielded firmware; no cross-version translation. |
| **LEP** | `2.0.0` (`protocol/VERSION`) | v2 product + v1 legacy read | shipped | See `protocol/spec/compatibility.md` and ADR 002. |
| **Relay** | `0.5.0` last released; `release/lep-v2` | emit v2; decode v1+v2 | 0.x — pilot gateway | `internal/match` parses identity from TLV 1. |
| **Trace** | `0.9.0`/`0.10.0`; `release/lep-v2` | emit v2; decode v1+v2 | 0.x — pilot cloud | TLV 16/23/24 + nested TLV 1. |
| **CLI / Simulator** | `release/lep-v2` | emit v2; decode v1+v2 | tooling | Not a compatibility boundary. |

## Rules

1. **v2 is the product contract.** All shipped products emit v2. **v1 is
   decode-only**: old fielded envelopes keep working, but v2 producers never
   emit v1. v2 was promoted per `protocol` ADR 002 + a release gate.
2. Unknown wire **versions** are rejected. Unknown **TLV types** are skipped by
   length. Unknown **flag bits** are rejected (`0x1F` known mask;
   `protocol/spec/compatibility.md`). TLV types 1–24.
3. v1 and v2 derive different HKDF keys (`laststate/latch/envelope/v1` vs
   `.../v2`); not interoperable by construction. A gateway must not silently
   translate between them.
4. Version numbers are read from checked-in version sources; update this file in
   the same change that bumps any of them.
5. **Deprecation/migration:** v1 fielded firmware keeps decoding; upgrade
   producers to 2.x via OTA to emit v2; no gateway conversion.

## Reconciled references

- `protocol/spec/compatibility.md` marks v2 product wire + v1 legacy read-only.
- `protocol/FREEZE.md` is titled "Frozen product wire".
- `laststate/docs/POSITIONING.md` owns the commercial SKU tree.
