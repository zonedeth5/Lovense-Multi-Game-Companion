# TASK-POC-TLS-001 — Implementation Checklist

**Authority:** Approved design and implementation plan dated 2026-12-15.
**Scope:** Standalone Windows PowerShell 5.1 TLS identity diagnostic for the documented Lovense Remote PC endpoint.
**Status:** IMPLEMENTATION_IN_PROGRESS; Task 1 source authored, offline test execution pending.
**Hard boundary:** Never sign into or operate the user's Lovense/game account. No game launch/session, device commands, HTTP/API requests, device discovery, LAN scan, report file, telemetry, upload, background polling, TLS bypass, trust-all callback, elevation, or machine-wide configuration change. The diagnostic may only perform the bounded DNS, TCP, strict TLS and negative-hostname checks in the approved plan.

## Tier 1 — Outcome and acceptance

- [ ] TLSC-001.1 Deliver a standalone user-launched Windows GUI with explicit one-shot diagnostic.
- [ ] TLSC-001.2 Report DNS and TCP outcomes separately and stop dependent stages after failure.
- [ ] TLSC-001.3 Validate positive TLS with exact endpoint hostname and operating-system trust/hostname checks; accept only no policy errors.
- [ ] TLSC-001.4 Run negative hostname control against the same resolved address; count the expected strict rejection as successful negative control.
- [ ] TLSC-001.5 Preserve the existing hardware diagnostics utility unchanged.
- [ ] TLSC-001.6 Keep actual Windows endpoint acceptance distinct from offline tests; live endpoint acceptance remains user-run and NOT_RUN until the user runs it.

## Tier 2 — Implementation workstreams

### A. Result model and certificate policy
- [x] TLSC-002.1 Write tests first for result fields/statuses, certificate metadata, absent certificate, and strict policy acceptance.
- [x] TLSC-002.2 Test rejection of each non-empty SslPolicyErrors value.
- [x] TLSC-002.3 Implement DiagnosticCore.ps1 result and certificate-summary functions; no permissive validation mode.
- [ ] TLSC-002.4 Execute the exact PowerShell 5.1 offline test command and preserve raw output.

### B. Bounded probe
- [ ] TLSC-003.1 Add injectable seams and tests for stage ordering, timeouts, hostname selection and negative-control expectation.
- [ ] TLSC-003.2 Implement one bounded DNS lookup and one-address TCP connect.
- [ ] TLSC-003.3 Implement strict positive SslStream handshake with exact endpoint hostname.
- [ ] TLSC-003.4 Implement same-IP negative hostname handshake; require strict hostname rejection.
- [ ] TLSC-003.5 Close streams/sockets in finally; ensure no retries, polling, HTTP, command, report or upload path.
- [ ] TLSC-003.6 Execute offline tests and preserve exact command/output/environment.

### C. Windows UI and launcher
- [ ] TLSC-004.1 Implement one Run diagnostic button and read-only result display.
- [ ] TLSC-004.2 Keep UI responsive; bound operation and cancel/abandon safely on close.
- [ ] TLSC-004.3 Add relative-path launcher using Windows PowerShell -NoProfile; no elevation or persistent policy change.
- [ ] TLSC-004.4 Document endpoint, scope, privacy, run instructions, status meanings and limitations.
- [ ] TLSC-004.5 Inspect all new files for prohibited operations and verify hardware collector unchanged.

### D. Packaging and persistence
- [ ] TLSC-005.1 Add root documentation link without changing existing diagnostic instructions.
- [ ] TLSC-005.2 Record exact tests, raw results, environment, commit/blob identities and unresolved limitations.
- [ ] TLSC-005.3 Fetch back every changed file and verify exact content.
- [ ] TLSC-005.4 Update queue and handoff; do not mark overall task complete before acceptance.
- [ ] TLSC-005.5 Record user-run Windows endpoint result only after user supplies it; never infer TLS success from offline tests.

## Tier 3 — Evidence and execution record

| Item | Status | Evidence | Notes |
|---|---|---|---|
| Design | DONE_LOCALLY | VERIFIED repository fetchback | Design commit 09d099bc7e224378bdaf0820b9758c63c12f4e25 |
| Implementation plan | APPROVED | USER_AUTHORIZED in this conversation | Plan commit 263dcf43d974b6ae49d427cb5381de366e652599 |
| Source implementation | AUTHORED | FETCHBACK_VERIFIED | DiagnosticCore.ps1 blob 435a4031b1662a9693da74601307598dd389ba72; runtime unverified |
| Offline tests | NOT_RUN | NOT_RUN | No test execution claimed |
| Windows GUI execution | NOT_RUN | NOT_RUN | No Windows execution claimed |
| Endpoint DNS/TCP/TLS | NOT_RUN | NOT_RUN | No endpoint handshake claimed |
| Game/account/device interaction | PROHIBITED | NOT_USED | No login, game session or device command |

## Recursive audit rule

Before closing a future implementation slice, count every primary and child item, verify unique stable IDs, confirm no missing/orphan child IDs, and ensure no checked parent has open descendants. A parent can be marked complete only when its child acceptance conditions are satisfied. Current audit at creation: 26 primary items, 0 checked, 26 open, 0 dotted-child rows, 0 duplicate IDs, 0 missing IDs, 0 orphan children, 0 checked parents with open descendants. These counts describe the checklist structure only, not implementation completion.


## Stage evidence record — Run 2 / Global Cycle 98 / Turn 34

- Stage 4 technical-verification matrix: research/TLS-TEST-FIRST-ACCEPTANCE-MATRIX-2026-12-15.md.
- Synthetic model check: 12/12 policy cases and 11/11 outcome cases matched expected classifications; DERIVATION + SIMULATION only.
- PowerShell offline tests: NOT_RUN. Production source: NOT_STARTED. Windows runtime and endpoint: NOT_RUN.
- Checklist remains 26 primary items, 0 checked, 26 open. The matrix is design/test specification, not completion of TLSC-002.1 or any implementation item.
- Governance sequencing note: Turn 33's adversarial review is retained as historical anticipatory work; ATOMIC_READ_MAP.md Stage 4 technical verification is completed in Turn 34, with Stage 5 adversarial review next.


## Run 2 / Global Cycle 98 / Turn 35 — Test authoring record

- Stage 5 adversarial review completed; report blob `9b91906e6762555524d54a56a863a2ac5e44bc52`.
- TLSC-002.1 and TLSC-002.2: test cases authored in `tests/Test-DiagnosticCore.ps1`; fetched-back blob `2116153a673f216d6507bf48b3bd6b4df4977084`.
- Assertions include all non-empty `SslPolicyErrors` combinations and certificate metadata formatting using an embedded synthetic certificate.
- Test execution NOT_RUN: Windows PowerShell 5.1 unavailable in this environment. Source implementation remains NOT_STARTED.
- Current checklist count: 2 checked, 24 open; this is authoring progress only, not test acceptance.


## Run 2 / Global Cycle 143 / Turn 2 — Task 1 source implementation

- TLSC-002.3 source authored in `DiagnosticCore.ps1`; fetched-back blob `435a4031b1662a9693da74601307598dd389ba72`.
- TLSC-002.1 and TLSC-002.2 remain authoring-complete only. TLSC-002.4 remains OPEN: exact Windows PowerShell 5.1 test execution and raw output are required.
- No Windows PowerShell 5.1 or `pwsh` runtime was available here; test status NOT_RUN. GitHub Actions returned no push runs for the initial source commit.
- Checklist status: 3 checked, 23 open. No implementation acceptance is inferred from source creation.
