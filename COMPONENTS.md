# Pinned components

`trace`, `relay`, `billing-service` and `simulator` are git submodules
tracking `main`. The SHAs below are the revisions this distribution was last
booted and smoke-tested against.

| Component       | Upstream                                        | Revision                                 | Describe      |
|-----------------|-------------------------------------------------|------------------------------------------|---------------|
| trace           | https://github.com/laststate/trace.git          | `258e36914bda5adb5c4e0143f108230adaba42ab` | v0.9.0-40-g258e369 |
| relay           | https://github.com/laststate/relay.git          | `60f66b9215cc3b1009219803cda15de4b0496b99` | v0.5.0-14-g60f66b9 |
| billing-service | https://github.com/laststate/billing-service.git| `31e371bf13fc882163d5f133199357d101593e27` | v0.2.0-10-g31e371b |
| simulator       | https://github.com/laststate/simulator.git      | `42cb2ac982a8660de2158f835cbe03819a6935d5` | v0.1.0-7-g42cb2ac  |

Verify with `git submodule status`. To move to newer upstream work, run
`scripts/update.sh` (or `scripts/update.ps1`), boot the stack, run the smoke
checks, then commit the new gitlinks together with this file.

Licenses: `trace` is AGPL-3.0, `relay` and `simulator` are Apache-2.0,
`billing-service` is proprietary.
