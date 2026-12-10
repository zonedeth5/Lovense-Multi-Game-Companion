# Core Command Safety — Offline Test Plan

**Status:** PARTIALLY_EXECUTED; CORE-TST-001 target validation has deterministic offline results; remaining planned cases are NOT_RUN.  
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


## Execution record — Run 1 / Cycle 39

- Scope: explicit Stop target validation only; no authorization grant, scheduler, adapter dispatch, or device behavior tested.
- Environment: OpenJDK 21.0.12.1 / javac 21.0.12.1; Linux x86_64.
- Command: `./scripts/test-core-command-safety.sh`.
- Compiler: `javac -Xlint:all -Werror`; runtime: `java -ea`.
- Result: exit 0; 44 assertions across 10 target-validation scenarios; stderr empty.
- TDD evidence: initial test compilation failed because the validator type did not exist (28 expected compiler errors); a later wildcard alias regression test failed before the alias was added; final suite passed.
- Covered: missing/null/empty target; whitespace and control characters; wildcard aliases; unavailable/mismatched snapshot; unknown/duplicate target; stale snapshot at the exclusive expiry boundary; monotonic clock regression; one-nanosecond-before-expiry acceptance; invalid finite freshness configuration; valid explicit target.
- Policy parameter: default snapshot max age = 5 seconds, exclusive expiry. This is a conservative application policy default, not a Lovense guarantee or empirically established safe interval.
- Raw outputs: `tests/results/target-validator-cycle39-red.stderr`, `target-validator-cycle39-wildcard-red.stderr`, and `target-validator-cycle39-green.txt`.
- Limitations: no Maven/Gradle build descriptor or pre-existing test framework was present in the inspected tree; this run compiles all Java sources with a dependency-free harness. Authorization lifetime, queue/transport deadlines, adapter integration, and all live/device behavior remain NOT_RUN.
