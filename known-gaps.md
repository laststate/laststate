# Known gaps / residual (LEP v2 RC)

- **Not hardware-tested.** No physical HIL; no independent hardware qualification.
- **No independent audit.** No independent external security/crypto audit produced; none claimed.
- **Codegen**: implemented registry->C/Rust/Go/TS + CI drift gate (not merely drift-guard); see protocol registry + consumer codegen. Not verified green on GitHub Actions in this session.
- **Ordered merge / signed tag / pins**: blocked on Not-0x review approval; no git signing key configured. Pins for laststate submodules not updated to merged SHAs because merge is pending.
- **LS-P1-004**: closed with live E2E evidence pending ordered merge (see docs/audits/findings.json + laststate/e2e-evidence).
- **gitleaks / syft / fuzz smoke**: pre-existing CI infra failures on release branches (gitleaks license; syft install; `-fuzz=Fuzz` matching multiple tests) not introduced by this change; not relaxed.
- **Preserved**: trace's two original untracked files (diagnose_addr2line.ps1, elfcheck.go) untouched.
