# Core Command Safety — Threat Model

## Assets

- User consent and control.
- Correct toy targeting.
- Device safety limits and Stop priority.
- Bridge endpoint configuration and TLS trust.
- Command integrity, idempotency, queue state, and auditability.
- Private device identifiers and local diagnostics.

## Threats and failure modes

| Threat/failure | Required mitigation | Evidence state |
|---|---|---|
| Missing/blank/wildcard target | Reject before queue/transport; never rely on API all-toys default | DEFINITION |
| Stale or spoofed discovery identity | Bind target to current validated discovery snapshot and expiry | PROPOSED |
| Unintended or replayed command | Explicit action authorization, command identity, deduplication | DEFINITION / PROPOSED |
| Malformed parameters or indefinite activation | Typed validation; finite duration and bounded intensity | DEFINITION |
| Queue flooding or duplicate activation | Capacity 32, duplicate suppression, cooldown | DEFINITION |
| Stop delayed behind ordinary work | Highest priority; pre-empt queued work | DEFINITION |
| Stop delivery uncertain | Mark UNCERTAIN; block ordinary actuation; user intervention | DEFINITION |
| TLS interception or wrong host | Default certificate-chain and hostname validation; no bypass/fallback | DEFINITION |
| Sensitive identifiers in logs | Minimize/redact; local-only diagnostics | DEFINITION |
| Module bypasses shared policy | No module-owned adapter; architecture/contract tests | PROPOSED |

## Operational boundary

All work in this workspace is offline. No device commands, live game/account actions, original game-file operations, process attachment, traffic interception, or anti-cheat interaction are authorized.
