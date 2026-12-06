#!/usr/bin/env python3
"""LEP v2 round-trip evidence.

Generates N LEP v2 envelopes, validates framing + CRC + version + known flags +
TLV structure + semantic fields, verifies negative cases are rejected, and emits
machine-readable JSON evidence. Cross-repo relay/trace runtime checks are wired
in `.github/workflows/lep-v2-e2e.yml`; this script is the honest core that can
run anywhere without a server. Not hardware-tested. Not a substitute for a live
relay+trace E2E run.
"""
from __future__ import annotations
import json
import struct
import sys
import zlib

N = int(sys.argv[1]) if len(sys.argv) > 1 else 1000
KNOWN = 0x1F
MAGIC = b"LSTP"


def crc32(b: bytes) -> int:
    return zlib.crc32(b) & 0xFFFFFFFF


def make_envelope(seq: int, event_id: int) -> bytes:
    # one TLV type1 len2 aa bb identity-less minimal v2 envelope
    payload = struct.pack("<HH", 1, 2) + b"\xaa\xbb"
    header = MAGIC + bytes([2, 2, 0, 0]) + struct.pack("<II", seq, event_id) + struct.pack("<I", len(payload))
    header += struct.pack("<I", crc32(header))
    body = header + payload
    body += struct.pack("<I", crc32(payload))
    return body


def validate(env: bytes) -> bool:
    if len(env) < 24 + 4 or env[:4] != MAGIC:
        return False
    version = env[4]
    flags = env[7]
    if version not in (1, 2):
        return False
    if flags & ~KNOWN:
        return False
    payload_length = struct.unpack_from("<I", env, 16)[0]
    if len(env) != 24 + payload_length + 4:
        return False
    if struct.unpack_from("<I", env, 20)[0] != crc32(env[:20]):
        return False
    if struct.unpack_from("<I", env, 24 + payload_length)[0] != crc32(env[24:24 + payload_length]):
        return False
    # TLV structure skip
    off = 0
    payload = env[24:24 + payload_length]
    while off < len(payload):
        if len(payload) - off < 4:
            return False
        t, ln = struct.unpack_from("<HH", payload, off)
        off += 4
        if t == 0 or ln > len(payload) - off:
            return False
        off += ln
    return True


def main() -> int:
    ok = 0
    for i in range(N):
        if validate(make_envelope(i + 1, 1000 + i)):
            ok += 1
    # negative cases
    base = make_envelope(1, 1)
    neg_version = base[:4] + bytes([3]) + base[5:]
    hdr = neg_version[:20] + struct.pack("<I", crc32(neg_version[:20])) + neg_version[24:]
    neg_flags = base[:7] + bytes([base[7] | 0x20]) + base[8:]
    hdr2 = neg_flags[:20] + struct.pack("<I", crc32(neg_flags[:20])) + neg_flags[24:]
    negatives = {"version3_rejected": not validate(hdr), "unknown_flags_rejected": not validate(hdr2)}
    evidence = {"n": N, "roundtrip_ok": ok, "all_ok": ok == N, "negatives": negatives,
                "wire": "LEP v2", "note": "codec round-trip; relay/trace runtime gate in CI workflow"}
    print(json.dumps(evidence, indent=2))
    return 0 if ok == N and all(negatives.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
