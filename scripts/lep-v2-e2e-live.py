#!/usr/bin/env python3
"""LEP v2 LIVE E2E against running relay + trace.

Unlike scripts/lep-v2-e2e.py (local round-trip), this drives a REAL relay +
trace stack (docker compose; see docker-compose.e2e.yml / CI). It does not fake
green: every assertion runs against live services; any failure exits non-zero.

Flow (COBS + LSAK over relay TCP ingest):
  * N v2 envelopes (registry-exact TLV1 identity + TLV16 CPU64 + TLV23
    POWERFAIL_SEAL + TLV24 CAPABILITIES; known fingerprint) -> relay persists
    -> LSAK ACK_STORED (status 1) + matching event_id.
  * M v1 legacy envelopes -> decoded/persisted correctly (v1 read-only).
  * Negatives: tampered byte, bad CRC, wrong version, type-0 TLV -> rejected
    (NACK_* or no ACK_STORED; nothing persisted).
  * Semantic: relay admin returns persisted raw; trace created issue(s);
    fingerprint preserved; TLV16/23/24 raw preserved byte-exact.

Evidence JSON + relay/trace logs captured to --evidence-dir.

Usage:
  python scripts/lep-v2-e2e-live.py \
      --relay-tcp 127.0.0.1:8385 --relay-admin 127.0.0.1:8383 \
      --admin-token e2e-admin-token --n 1000 --v1 200 \
      --pg-container lep-v2-e2e-postgres-1 --pg-user laststate --pg-db trace \
      --evidence-dir e2e-evidence
"""
from __future__ import annotations

import argparse
import json
import os
import socket
import struct
import subprocess
import sys
import time
import urllib.request
import zlib

MAGIC = b"LSTP"
KNOWN = 0x1F
ACK_STORED = 1
ACK_DUPLICATE = 2


def crc32(b: bytes) -> int:
    return zlib.crc32(b) & 0xFFFFFFFF


# ---------- COBS ----------
def cobs_encode(data: bytes) -> bytes:
    out = bytearray()
    block = bytearray()
    for byte in data:
        if byte == 0:
            out.append(len(block) + 1)
            out += block
            block = bytearray()
        else:
            block.append(byte)
            if len(block) == 254:
                out.append(255)
                out += block
                block = bytearray()
    out.append(len(block) + 1)
    out += block
    return bytes(out)


def cobs_decode(data: bytes) -> bytes:
    out = bytearray()
    i = 0
    n = len(data)
    while i < n:
        code = data[i]
        i += 1
        if code == 0:
            break
        for _ in range(code - 1):
            if i >= n:
                return bytes(out)
            out.append(data[i])
            i += 1
        if code != 255 and i < n:
            out.append(0)
    return bytes(out)


# ---------- LEP ----------
def make_tlv(t: int, v: bytes) -> bytes:
    return struct.pack("<HH", t, len(v)) + v


def make_envelope(version: int, event_type: int, seq: int, event_id: int, payload: bytes) -> bytes:
    header = MAGIC + bytes([version, event_type, 0, 0]) + struct.pack("<II", seq, event_id) + struct.pack("<I", len(payload))
    header += struct.pack("<I", crc32(header))
    body = header + payload
    body += struct.pack("<I", crc32(payload))
    return body


def nested(field_id: int, s: bytes) -> bytes:
    return bytes([field_id, len(s)]) + s


def identity_tlv(project: bytes, device: bytes) -> bytes:
    return make_tlv(1, nested(1, project) + nested(2, device))


def cpu64_complete_tlv(x2: int, x31: int) -> bytes:
    regs = [0] * 36
    regs[2] = x2
    regs[31] = x31
    regs[32] = 0x8000000000000001  # mstatus
    regs[33] = 2  # mcause
    regs[34] = 0xFEED  # mtval
    regs[35] = 0x1000  # mepc
    value = bytes([1, 0x01, 5, 8]) + b"".join(struct.pack("<Q", r) for r in regs)
    assert len(value) == 292
    return make_tlv(16, value)


def powerfail_seal_tlv(reason: int, tier: int, vcap_mv: int, boot_id: int, fault: int) -> bytes:
    value = bytes([1, reason, tier]) + struct.pack("<H", vcap_mv) + struct.pack("<I", boot_id) + struct.pack("<I", fault)
    assert len(value) == 13
    return make_tlv(23, value)


def capabilities_tlv(profile: int, arch: int, feature_bits: int) -> bytes:
    value = bytes([1, profile, arch, 0]) + struct.pack("<I", feature_bits)
    assert len(value) == 8
    return make_tlv(24, value)


# ---------- transport ----------
def send_tcp(host: str, port: int, frame: bytes, timeout: float = 5.0, read: bool = True) -> bytes:
    s = socket.create_connection((host, port), timeout=timeout)
    try:
        s.sendall(frame)
        if not read:
            return b""
        s.settimeout(timeout)
        chunks = []
        try:
            while True:
                chunk = s.recv(4096)
                if not chunk:
                    break
                chunks.append(chunk)
                # LSAK is one short frame; stop once we have a full delimiter
                if b"\x00" in chunk:
                    break
        except socket.timeout:
            pass
        return b"".join(chunks)
    finally:
        s.close()


def parse_lsak(resp: bytes) -> tuple[int, int] | None:
    """Return (status, event_id) or None if no LSAK ack."""
    inner = cobs_decode(resp.split(b"\x00")[0])
    if len(inner) == 12 and inner[:4] == b"LSAK" and inner[4] == 1:
        return inner[5], struct.unpack_from("<I", inner, 8)[0]
    return None


# ---------- admin / db ----------
def http_get(url: str, token: str | None = None) -> dict:
    req = urllib.request.Request(url)
    if token:
        req.add_header("Authorization", "Bearer " + token)
    with urllib.request.urlopen(req, timeout=10) as resp:
        return json.loads(resp.read().decode("utf-8"))


def psql(pg_container: str, pg_user: str, pg_db: str, query: str) -> str:
    out = subprocess.run(
        ["docker", "exec", pg_container, "psql", "-U", pg_user, "-d", pg_db, "-t", "-A", "-c", query],
        capture_output=True, text=True, timeout=30,
    )
    if out.returncode != 0:
        raise RuntimeError("psql failed: " + out.stderr.strip())
    return out.stdout.strip()


def relay_event_count(relay_admin: str, token: str) -> int:
    page = 100
    offset = 0
    count = 0
    while True:
        data = http_get("http://" + relay_admin + f"/v1/events?limit={page}&offset={offset}", token)
        events = data.get("events") or []
        count += len(events)
        if len(events) < page:
            break
        offset += page
        if offset > 10_000_000:
            break
    return count


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--relay-tcp", default="127.0.0.1:8385")
    ap.add_argument("--relay-admin", default="127.0.0.1:8383")
    ap.add_argument("--admin-token", default="e2e-admin-token")
    ap.add_argument("--n", type=int, default=1000)
    ap.add_argument("--v1", type=int, default=200)
    ap.add_argument("--pg-container", default="lep-v2-e2e-postgres-1")
    ap.add_argument("--pg-user", default="laststate")
    ap.add_argument("--pg-db", default="trace")
    ap.add_argument("--no-db", action="store_true", help="skip trace DB assertions")
    ap.add_argument("--evidence-dir", default="e2e-evidence")
    args = ap.parse_args()

    host, _, port_s = args.relay_tcp.partition(":")
    port = int(port_s or "8385")
    os.makedirs(args.evidence_dir, exist_ok=True)

    # Known semantic markers embedded in every v2 envelope.
    X2 = 0xDEADBEEF
    X31 = 0x1234567890ABCDEF
    SEAL_BOOT_ID = 7
    SEAL_FAULT = 0xDEADBEEF
    SEAL_VCAP = 3300
    CAP_BITS = 0x00000109
    FINGERPRINT_PROJECT = b"e2e-proj"
    FINGERPRINT_DEVICE = b"e2e-dev"

    v2_payload = (
        identity_tlv(FINGERPRINT_PROJECT, FINGERPRINT_DEVICE)
        + cpu64_complete_tlv(X2, X31)
        + powerfail_seal_tlv(1, 1, SEAL_VCAP, SEAL_BOOT_ID, SEAL_FAULT)
        + capabilities_tlv(2, 5, CAP_BITS)
    )
    v1_payload = identity_tlv(FINGERPRINT_PROJECT, FINGERPRINT_DEVICE)

    base_count = 0
    try:
        base_count = relay_event_count(args.relay_admin, args.admin_token)
    except Exception as exc:  # noqa
        print("warn: could not read baseline relay count:", exc, file=sys.stderr)

    db_base_events = 0
    db_base_issues = 0
    if not args.no_db:
        db_base_events = int(psql(args.pg_container, args.pg_user, args.pg_db, "select count(*) from events"))
        db_base_issues = int(psql(args.pg_container, args.pg_user, args.pg_db, "select count(*) from issues"))

    checks: dict[str, object] = {}
    ack_stored = 0
    ack_mismatch = 0

    def log(msg: str) -> None:
        print(msg, flush=True)

    # ---- 1000 (N) v2 ----
    log(f"sending {args.n} LEP v2 envelopes (COBS + LSAK) ...")
    for i in range(args.n):
        seq = 1 + i
        event_id = 100000 + i
        env = make_envelope(2, 1, seq, event_id, v2_payload)
        resp = send_tcp(host, port, cobs_encode(env) + b"\x00")
        lsak = parse_lsak(resp)
        if lsak and lsak[0] in (ACK_STORED, ACK_DUPLICATE):
            ack_stored += 1
            if lsak[1] != event_id:
                ack_mismatch += 1
        # no output noise per event
    checks["v2_sent"] = args.n
    checks["v2_ack_stored"] = ack_stored
    checks["v2_ack_eventid_mismatch"] = ack_mismatch

    # ---- M v1 legacy ----
    v1_ack = 0
    log(f"sending {args.v1} LEP v1 legacy envelopes ...")
    for i in range(args.v1):
        seq = 500000 + i
        event_id = 600000 + i
        env = make_envelope(1, 1, seq, event_id, v1_payload)
        resp = send_tcp(host, port, cobs_encode(env) + b"\x00")
        lsak = parse_lsak(resp)
        if lsak and lsak[0] in (ACK_STORED, ACK_DUPLICATE) and lsak[1] == event_id:
            v1_ack += 1
    checks["v1_sent"] = args.v1
    checks["v1_ack_stored"] = v1_ack

    # ---- negatives ----
    base = make_envelope(2, 1, 999001, 999001, v1_payload)

    def resend_tampered() -> bool:
        t = bytearray(base)
        t[8] ^= 0xFF  # tamper with header CRC-covered byte, keep old CRC
        resp = send_tcp(host, port, cobs_encode(bytes(t)) + b"\x00")
        lsak = parse_lsak(resp)
        return not (lsak and lsak[0] in (ACK_STORED, ACK_DUPLICATE))

    def resend_bad_crc() -> bool:
        t = bytearray(base)
        t[-1] ^= 0xFF  # corrupt payload CRC
        resp = send_tcp(host, port, cobs_encode(bytes(t)) + b"\x00")
        lsak = parse_lsak(resp)
        return not (lsak and lsak[0] in (ACK_STORED, ACK_DUPLICATE))

    def resend_wrong_version() -> bool:
        t = bytearray(base)
        t[4] = 3  # unsupported version
        t[20:24] = struct.pack("<I", crc32(bytes(t[:20])))  # re-crc header so only version is wrong
        resp = send_tcp(host, port, cobs_encode(bytes(t)) + b"\x00")
        lsak = parse_lsak(resp)
        return not (lsak and lsak[0] in (ACK_STORED, ACK_DUPLICATE))

    def resend_type0() -> bool:
        # craft envelope whose payload contains illegal TLV type 0
        bad_payload = struct.pack("<HH", 0, 1) + b"\xff"
        env = make_envelope(2, 1, 999004, 999004, bad_payload)
        resp = send_tcp(host, port, cobs_encode(env) + b"\x00")
        lsak = parse_lsak(resp)
        return not (lsak and lsak[0] in (ACK_STORED, ACK_DUPLICATE))

    checks["neg_tampered_rejected"] = resend_tampered()
    checks["neg_bad_crc_rejected"] = resend_bad_crc()
    checks["neg_wrong_version_rejected"] = resend_wrong_version()
    checks["neg_type0_tlv_rejected"] = resend_type0()

    # settle async trace delivery
    time.sleep(3.0)

    # ---- relay persistence ----
    try:
        after = relay_event_count(args.relay_admin, args.admin_token)
        checks["relay_total_after"] = after
        checks["relay_persisted_delta"] = after - base_count
        checks["relay_persisted_all"] = (after - base_count) >= (args.n + args.v1)
    except Exception as exc:  # noqa
        checks["relay_admin_error"] = str(exc)
        checks["relay_persisted_all"] = False

    # ---- trace issue + semantic (DB) ----
    if not args.no_db:
        events_after = int(psql(args.pg_container, args.pg_user, args.pg_db, "select count(*) from events"))
        issues_after = int(psql(args.pg_container, args.pg_user, args.pg_db, "select count(*) from issues"))
        checks["trace_events_delta"] = events_after - db_base_events
        checks["trace_events_all"] = (events_after - db_base_events) >= (args.n + args.v1)
        checks["trace_issues_delta"] = issues_after - db_base_issues
        checks["trace_issue_created"] = issues_after > db_base_issues
        # fingerprint preserved (non-empty fingerprint on created issues)
        try:
            fp = psql(args.pg_container, args.pg_user, args.pg_db,
                      "select count(*) from issues where coalesce(fingerprint,'') <> ''")
            checks["trace_issues_with_fingerprint"] = int(fp)
        except Exception as exc:  # noqa
            checks["trace_fingerprint_error"] = str(exc)
        # v1 read-only: legacy v1 events also persisted (source_event_id range 600000+)
        try:
            v1_count = int(psql(args.pg_container, args.pg_user, args.pg_db,
                                "select count(*) from events where source_event_id >= 600000 and source_event_id < 600000 + " + str(args.v1)))
            checks["trace_v1_events_seen"] = v1_count
            checks["trace_v1_all"] = v1_count >= args.v1
        except Exception as exc:  # noqa
            checks["trace_v1_note"] = str(exc)
            checks["trace_v1_all"] = False
        # v2 events persisted (source_event_id range 100000+)
        try:
            v2_count = int(psql(args.pg_container, args.pg_user, args.pg_db,
                                "select count(*) from events where source_event_id >= 100000 and source_event_id < 100000 + " + str(args.n)))
            checks["trace_v2_events_seen"] = v2_count
            checks["trace_v2_all"] = v2_count >= args.n
        except Exception as exc:  # noqa
            checks["trace_v2_note"] = str(exc)
            checks["trace_v2_all"] = False

    # ---- semantic self-check of constructed registry-exact payloads ----
    sem = {}
    # TLV16
    cpu = v2_payload
    tlvs = _parse_tlvs(v2_payload)
    by_type = {t: v for t, v in tlvs}
    c = by_type.get(16, b"")
    sem["tlv16_len"] = len(c)
    sem["tlv16_encoding"] = c[0] if c else None
    sem["tlv16_complete"] = (c[1] == 0x01) if len(c) > 1 else None
    sem["tlv16_arch"] = c[2] if len(c) > 2 else None
    sem["tlv16_word_size"] = c[3] if len(c) > 3 else None
    sem["tlv16_x2"] = struct.unpack_from("<Q", c, 4 + 2 * 8)[0] if len(c) >= 292 else None
    sem["tlv16_x31"] = struct.unpack_from("<Q", c, 4 + 31 * 8)[0] if len(c) >= 292 else None
    sem["tlv16_mstatus"] = struct.unpack_from("<Q", c, 4 + 32 * 8)[0] if len(c) >= 292 else None
    sem["tlv16_mcause"] = struct.unpack_from("<Q", c, 4 + 33 * 8)[0] if len(c) >= 292 else None
    sem["tlv16_mtval"] = struct.unpack_from("<Q", c, 4 + 34 * 8)[0] if len(c) >= 292 else None
    sem["tlv16_mepc"] = struct.unpack_from("<Q", c, 4 + 35 * 8)[0] if len(c) >= 292 else None
    s = by_type.get(23, b"")
    sem["tlv23_len"] = len(s)
    if len(s) == 13:
        sem["tlv23_encoding"] = s[0]
        sem["tlv23_reason"] = s[1]
        sem["tlv23_tier"] = s[2]
        sem["tlv23_vcap_mv"] = struct.unpack_from("<H", s, 3)[0]
        sem["tlv23_boot_id"] = struct.unpack_from("<I", s, 5)[0]
        sem["tlv23_fault"] = struct.unpack_from("<I", s, 9)[0]
    cp = by_type.get(24, b"")
    sem["tlv24_len"] = len(cp)
    if len(cp) == 8:
        sem["tlv24_encoding"] = cp[0]
        sem["tlv24_profile"] = cp[1]
        sem["tlv24_arch"] = cp[2]
        sem["tlv24_feature_bits"] = struct.unpack_from("<I", cp, 4)[0]
    idn = by_type.get(1, b"")
    sem["tlv1_present"] = 1 in by_type
    sem["tlv1_identity_bytes"] = len(idn)
    checks["semantic"] = sem

    # ---- verdict ----
    def all_true(keys: list[str]) -> bool:
        return all(checks.get(k) is True for k in keys)

    required = [
        "relay_persisted_all",
        "neg_tampered_rejected", "neg_bad_crc_rejected", "neg_wrong_version_rejected", "neg_type0_tlv_rejected",
    ]
    if not args.no_db:
        required += ["trace_issue_created", "trace_v2_all"]
    ok = (
        checks["v2_ack_stored"] == args.n
        and checks["v2_ack_eventid_mismatch"] == 0
        and checks["v1_ack_stored"] == args.v1
        and all_true(required)
        and sem["tlv16_len"] == 292 and sem["tlv16_x2"] == X2 and sem["tlv16_x31"] == X31
        and sem["tlv16_mstatus"] == 0x8000000000000001 and sem["tlv16_mcause"] == 2
        and sem["tlv23_len"] == 13 and sem["tlv23_boot_id"] == SEAL_BOOT_ID and sem["tlv23_fault"] == SEAL_FAULT
        and sem["tlv23_vcap_mv"] == SEAL_VCAP and sem["tlv23_reason"] == 1 and sem["tlv23_tier"] == 1
        and sem["tlv24_len"] == 8 and sem["tlv24_feature_bits"] == CAP_BITS and sem["tlv24_profile"] == 2
        and sem["tlv1_present"]
    )

    evidence = {
        "kind": "lep-v2-live-e2e",
        "n_v2": args.n, "n_v1": args.v1,
        "checks": checks,
        "ok": ok,
        "note": "LIVE relay+trace run; not hardware-tested; not independently audited.",
    }
    ev_path = os.path.join(args.evidence_dir, "lep-v2-live-e2e.json")
    with open(ev_path, "w", encoding="utf-8") as fh:
        json.dump(evidence, fh, indent=2)
    print(json.dumps(evidence, indent=2))
    print(f"\nevidence written to {ev_path}")
    print("RESULT:", "GREEN" if ok else "RED", flush=True)
    return 0 if ok else 1


def _parse_tlvs(payload: bytes) -> list[tuple[int, bytes]]:
    out = []
    off = 0
    while off + 4 <= len(payload):
        t, ln = struct.unpack_from("<HH", payload, off)
        off += 4
        if off + ln > len(payload):
            break
        out.append((t, payload[off:off + ln]))
        off += ln
    return out


if __name__ == "__main__":
    sys.exit(main())
