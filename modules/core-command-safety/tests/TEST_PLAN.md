# Core Command Safety — Offline Test Plan

**Status:** PLANNED; no tests have been run.  
**Execution environment:** isolated offline test environment with mocks and synthetic discovery/authorization fixtures only.

## Test strategy

- Unit tests for typed intent constructors and validation.
- Deterministic policy tests using fixed clock and discovery snapshots.
- Property/boundary tests for malformed identifiers and parameter ranges.
- Mock adapter contract tests for mapping and response normalization.
- State-machine tests for queue priority, timeout, disconnect, and uncertain delivery.
- Regression fixtures retained under tests/fixtures/; raw output under tests/results/.

## Required cases

| ID | Scenario | Expected |
|---|---|---|
| CORE-TST-001A | Missing target | Reject before queue/transport |
| CORE-TST-001B | Blank/whitespace target | Reject |
| CORE-TST-001C | Wildcard/all-toys target | Reject |
| CORE-TST-001D | Unknown target | Reject |
| CORE-TST-001E | Stale discovery snapshot | Reject |
| CORE-TST-001F | Valid explicit current target | Accept policy validation |
| CORE-TST-002 | Missing or mismatched authorization | Reject |
| CORE-TST-003A | Stop with timeSec 0 and explicit target | Accept only as Stop mapping |
| CORE-TST-003B | Activation with indefinite/zero duration | Reject |
| CORE-TST-004 | Priority, queue limit 32, duplicate, cooldown | Deterministic expected state |
| CORE-TST-005 | Timeout/disconnect/malformed response | UNCERTAIN or FAILED; fail-closed latch as specified |
| CORE-TST-006 | Reconnect after uncertainty | No automatic replay; user intervention required |

## Evidence retention

For each execution record exact command, runtime/toolchain versions, fixture revision, environment, raw stdout/stderr, exit status, and limitations. Keep simulation results separate from empirical transport/device results.

## Deferred joint verification

Actual HTTPS handshake, phone endpoint, pairing/authorization, physical Stop behavior, in-flight interruption, and end-to-end behavior remain NOT_RUN until separately approved joint verification.
