# Core Command Safety — Offline Test Plan

**Status:** PARTIALLY_EXECUTED; CORE-TST-001 target validation and CORE-TST-002 authorization binding have isolated deterministic offline harness results; all remaining planned cases are NOT_RUN.  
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


## Execution record — Run 1 / Cycle 40 — TASK-CORE-001-C

- Scope: transport-independent exact-action grant binding, monotonic expiry, atomic single-use consumption, bounded replay registry, and deterministic offline tests.
- Research inputs: SRC-CORE-006 Macaroons NDSS '14 and SRC-CORE-007 IETF RFC 9449; summarized in `research/2026-12-10-authorization-grants-and-replay-protection.md`.
- Environment: OpenJDK 21.0.12.1 / javac 21.0.12.1; isolated Linux container.
- Compiler: `javac -Xlint:all -Werror`; runtime: `java -ea`.
- Local verification command sequence: compile all local `src/main/java` and `src/test/java` sources; execute `domain.command.StopTargetValidatorTest` and `domain.command.AuthorizationGrantValidatorTest`.
- Result: exit 0; target validator 44 assertions across 10 scenarios; authorization grant validator 1,088 assertions across 16 scenarios; stderr empty.
- TDD evidence: initial compile failed because AuthorizationGrantValidator was absent (50 missing-symbol errors); shared-registry tests then failed to compile before ReplayRegistry existed (5 missing-symbol errors); a cross-validator clock-regression behavior test failed before shared clock tracking was added; final local harness passed.
- Grant rules: exact v1 command ID/kind/target ID/snapshot ID/generation/parameter SHA-256 binding; domain-separated digest also binds grant ID, action nonce, user-action ID, and monotonic issue/expiry instants; lifetime is finite and at most the configured maximum; expiry is exclusive; invalid checks do not consume; synchronized shared replay registry permits one use and fails closed at 1,024 live entries.
- Policy value: default grant lifetime = 5 seconds. This is a conservative application policy choice informed by short-lived credential patterns; neither RFC 9449 nor the Macaroons paper establishes 5 seconds as a safe/optimal value for this product.
- Verification limitation: the isolated container had no network access and no repository checkout. The local Java harness was reconstructed from the reviewed branch implementation and test cases; the committed GitHub files were fetched and reviewed, but the exact branch runner was not executed from a byte-identical clone. This is recorded as a verification limitation, not hidden.
- Not covered: trusted UI issuance/proof of human action, durable or multi-process replay state, admission/scheduler integration, adapter dispatch, live bridge/device behavior, or live game/account behavior.
- TDD result records are retained under `tests/results/target-validator-cycle40-*.txt`. The initial 50-error compiler transcript is summarized with representative stderr rather than copied in full; the 5-error shared-registry compile result and cross-validator clock-regression failure are retained as concise records; final green stdout is retained.


## Scheduler acceptance plan — TASK-CORE-001-D (design only, Run 1 / Cycle 46)

The scheduler design and required offline acceptance matrix are recorded in `../architecture/COMMAND_SCHEDULER_DESIGN.md`. No scheduler test has run. Implementation must cover invalid target/grant rejection, single grant consumption plus dispatch-time receipt/expiry/target revalidation, queue capacity 32, Stop priority and same-target pre-emption, FIFO, duplicate IDs, activation bounds, Stop-only sentinel mapping, cooldown/deadline boundaries after policy resolution, transport outcome normalization, uncertainty latch, no replay after reconnect, explicit recovery, and concurrency limits. Use synthetic fixtures and a mock adapter only; retain raw outputs and exact source/test identities.

Current evidence: design definition only. Java implementation, compilation, tests, live adapter, bridge, and device behavior remain NOT_RUN.

## Scheduler admission queue execution record — Run 1 / Cycle 47

- Source: `src/main/java/domain/command/CommandAdmissionQueue.java`.
- Test: `src/test/java/domain/command/CommandAdmissionQueueTest.java`.
- Environment: OpenJDK 21.0.12.1 / javac 21.0.12.1; Linux x86_64 container.
- RED command: compile test without production class; exit 1 with 33 expected missing-symbol/type errors.
- GREEN command: `javac -Xlint:all -Werror -d /tmp/core-scheduler/out src/main/java/domain/command/CommandAdmissionQueue.java src/test/java/domain/command/CommandAdmissionQueueTest.java`, then `java -ea -cp /tmp/core-scheduler/out domain.command.CommandAdmissionQueueTest`; exit 0; 5 scenarios passed; stderr empty.
- Mutation check: adding a positive-only check for monotonic expiry caused the signed-instant test to fail as expected; mutation removed; 5-scenario suite passed again.
- Covered: same-target Stop pre-emption, cross-target FIFO preservation, pending queue capacity 32, 33rd-command rejection, duplicate-ID reservation after dequeue, denied admission rejection, signed monotonic timestamp representation.
- Limits: focused pair only; exact branch-wide runner and prior validators not rerun in this container; no dispatch, adapter, bridge, device, game, or account test.


### Cycle 47 verification qualification

The reported 5-scenario GREEN run used a locally reconstructed source/test pair. Local Git-blob hashes did not match the fetched committed file blob IDs: source local `f6d617c37d4cc2608cfd15a3e186964b627e8922` vs repository `51b6a5036d9d73c34b19565954250f197821b62d`; test local `cd1324a5584925b49d4c9294c4f3615bf4e4ebde` vs repository `4ead0d04d4832e69ba72008e15f50f97d35a2669`. Treat the result as a local reconstruction check only. The committed branch files and full repository runner remain NOT_RUN; CORE-TST-009 acceptance is pending exact-byte checkout execution.


## Scheduler queue exact-byte execution — Run 1 / Cycle 48

- Exact source blob: `src/main/java/domain/command/CommandAdmissionQueue.java` — `51b6a5036d9d73c34b19565954250f197821b62d`.
- Exact test blob: `src/test/java/domain/command/CommandAdmissionQueueTest.java` — `4ead0d04d4832e69ba72008e15f50f97d35a2669`.
- `git hash-object` on the staged source and test matched both fetched GitHub blob IDs exactly.
- Environment: OpenJDK 21.0.12.1; javac 21.0.12.1; Linux x86_64.
- Command: `javac -Xlint:all -Werror -d /tmp/core-cycle48/out <exact source> <exact test>` followed by `java -ea -cp /tmp/core-cycle48/out domain.command.CommandAdmissionQueueTest`.
- Result: compile exit 0; `PASS: 5 scheduler admission queue scenarios`; runtime exit 0; stderr empty.
- This establishes exact-byte focused execution for CORE-TST-009. It does not establish full-repository runner success.
- Full runner `scripts/test-core-command-safety.sh`: NOT_RUN. Shallow clone failed because container DNS could not resolve `github.com`; remaining repository source/test files were unavailable locally. CORE-TST-010 remains open.
- No live bridge, device, game, or account operation.



## Cycle 49 runner audit — CORE-TST-010

2026-12-10 — Run 1 / Cycle 49
Objective: resolve CORE-TST-010 full-runner verification gap.
Evidence retrieved from community-development:
- STATE_CONSTITUTION.md v1.2; foundational agent instructions; atomic read map; module governance/instructions/checklist/handoff; scheduler design; test plan; queue; root footer.
- Exact committed blob identities confirmed by GitHub fetch for StopTargetValidator.java (d7d481516269eafebd4b716d9882233f8c6b3e94), AuthorizationGrantValidator.java (699fb249ec88a418703e90a287973276590f8d31), StopTargetValidatorTest.java (8c7c4720a53abdacc20612dad6ed92388a86937c), AuthorizationGrantValidatorTest.java (b0fa075ed1252be39e50c60a4364a2801d648f07), and scripts/test-core-command-safety.sh (bfdd1279a0e3d46524d0545445d21592c4f4d189).
- Runner inspection: compiles every .java under src/main/java and src/test/java with javac -Xlint:all -Werror; invokes StopTargetValidatorTest and AuthorizationGrantValidatorTest. It does not invoke CommandAdmissionQueueTest, although that class is present and previously passed its own exact-byte focused run in Cycle 48.
- Local environment: OpenJDK 21.0.12.1 and javac 21.0.12.1 available. /tmp/core-cycle48 contains only the exact queue source/test pair and compiled classes. github.com does not resolve in the container; no complete checkout exists. Connector fetch returns content to the conversation but does not stage files into the execution filesystem. Therefore the full repository runner was NOT_RUN; no claim of full-runner success.
Disposition: CORE-TST-010 remains NOT_RUN/BLOCKED on exact local staging of the remaining committed Java sources/tests. The runner's omission of CommandAdmissionQueueTest is an additional acceptance-coverage gap; fix it in a separate bounded task after baseline execution or include it in the test-runner correction. No source, runtime, game, account, bridge, or device behavior was changed or exercised.
Next: obtain a byte-preserving repository checkout/staging path, verify all Git blob IDs, then run the full runner and explicitly execute CommandAdmissionQueueTest; retain raw stdout/stderr and exit codes.

### Cycle 50 — exact-commit CI verification

- Added `.github/workflows/core-command-safety.yml` (commit `8837a3f24859ce453ee5be793dbcbc24cef3f407`) to execute the existing repository runner unchanged and separately invoke `CommandAdmissionQueueTest` on Java 21.
- GitHub Actions run `48696121830`, workflow `Core Command Safety`, run number 1, completed with conclusion `success` against exact triggering commit `8837a3f24859ce453ee5be793dbcbc24cef3f407`.
- Environment: Ubuntu 26.04 runner; Temurin Java `21.0.13+2`.
- Existing `scripts/test-core-command-safety.sh`: PASS; `StopTargetValidatorTest`: 44 assertions across 10 scenarios; `AuthorizationGrantValidatorTest`: 1,088 assertions across 16 scenarios.
- Separate queue harness: PASS; 5 scheduler admission queue scenarios.
- Workflow log confirms checkout at exact triggering commit, successful compile with `javac -Xlint:all -Werror`, and successful completion of both test steps. No live game, account, bridge, or device behavior was exercised.
- Follow-up hardening: commit `8130e4b282c0ecca04c3f0e40979ef9c773e3cbc` adds explicit `git hash-object` checks for all three production classes, all three test classes, and the runner script against the known GitHub blob IDs. This follow-up commit's CI run is pending verification; do not attribute the blob-check step to run `48696121830`.
- The existing runner still omits `CommandAdmissionQueueTest`; the workflow compensates by running it as a separate explicit step. Changing the canonical script is deferred until a separate scoped test-runner change is reviewed.

## Cycle 50 exact-commit execution results

- Run `48696121830` (`Core Command Safety`, commit `8837a3f24859ce453ee5be793dbcbc24cef3f407`) completed SUCCESS.
- `scripts/test-core-command-safety.sh`: PASS; `StopTargetValidatorTest`: 44 assertions / 10 scenarios; `AuthorizationGrantValidatorTest`: 1,088 assertions / 16 scenarios.
- Additional explicit `CommandAdmissionQueueTest`: PASS; 5 scheduler admission queue scenarios. All compilation used `javac -Xlint:all -Werror` on Temurin Java 21.0.13+2.
- Follow-up run `48696192165` (commit `8130e4b282c0ecca04c3f0e40979ef9c773e3cbc`) completed SUCCESS and verified seven exact Git blob IDs using `git hash-object` before running tests.
- This supersedes Cycle 49's NOT_RUN/BLOCKED result for CORE-TST-010. It does not establish dispatch, adapter, bridge, device, or live-game/account behavior.

## Adapter contract execution — Run 1 / Cycle 62

- Test: `src/test/java/domain/adapter/CommandAdapterContractTest.java`; production contract: `src/main/java/domain/adapter/CommandAdapter.java`.
- TDD RED: compiled the exact test against the existing typed intent dependency with the adapter interface absent; expected missing-symbol failure (20 compiler errors). Raw stderr SHA-256: `60cfbe58f4563601e6723e86f18345afdb0faffc920c2703d3c16e59e80e5a2c`.
- GREEN: OpenJDK 21.0.12.1 / javac 21.0.12.1; `javac -Xlint:all -Werror`; `java -ea`; exit 0; 5 scenarios passed; stderr empty.
- Scenarios: exact typed-intent pass-through; definite pre-delivery failure; API acknowledgement remains API-level; ambiguous delivery remains UNCERTAIN; malformed/reserved physical-completion outcome codes rejected.
- Exact committed Git blob IDs: adapter `86a0a567f60002a191c2f4d4ac40541860d04987`; test `9a82e8d8461ecb4692ae2c696947361baa6f86dc`.
- CI: GitHub Actions run `48809713503`, commit `8151782f69a6d4b1e68a1cc7108141d6b85f6436`, SUCCESS; exact blob check, existing core suite, queue harness, and adapter contract harness all succeeded.
- Limits: no scheduler integration, live adapter, network request, bridge, game/account, or device operation. API acknowledgement is not physical completion.


## Typed scheduler admission execution — Run 1 / Global Cycle 67 / Turn 1

- **Scope:** `ValidatedAdmissionPolicy` and `CommandAdmissionService`; explicit target validation, exact-action grant binding/consumption, bridge-session generation check, immutable admission receipt, and queue-capacity preflight. Offline synthetic fixtures only.
- **TDD RED:** GitHub Actions run `48821519020`, commit `4cb39328806db034b8eb09e29db84b386821a599`; exact blob checks passed, compilation failed as expected because `CommandAdmissionService` did not yet exist. Compiler reported unresolved `CommandAdmissionService` symbols in the new test.
- **Intervening CI pin mismatch:** run `48822128050` failed before Java compilation because a concurrent commit changed the canonical test runner while the workflow still pinned the previous runner blob. The workflow's expected runner identity was refreshed; this was not a code/test failure.
- **TDD GREEN:** run `48822727277`, commit `7341b88850c4e6d8f4e7ba37d29ec5f0d4278d3e`, SUCCESS. Exact committed Git blob identities passed. Temurin Java `21.0.13+2`; `javac -Xlint:all -Werror`; `java -ea`.
- **Results:** target validator 44 assertions / 10 scenarios; authorization validator 1,088 assertions / 16 scenarios; queue 5 scenarios; adapter contract 5 scenarios; typed admission 62 assertions / 7 scenarios. Exact stdout and RED/GREEN provenance retained in `tests/results/typed-admission-cycle67.txt`.
- **Typed-admission cases:** current explicit Stop target and receipt binding; ACTIVATE/STOP grant-kind binding; stale and unknown target rejection before grant consumption; snapshot-provider failure; invalid bridge-session generation; cross-service grant replay rejection; missing/expired grant rejection; queue-full rejection without consuming the grant.
- **Queue ordering change:** queue capacity is preflighted before admission policy invocation. Same-target Stop pre-emption is only applied after policy acceptance; a denied Stop does not remove queued activations.
- **Limits:** CI exact-commit execution is VERIFIED for the committed Java harness. No separate local execution this turn. No dispatch-time receipt revalidation, adapter dispatch, one-in-flight/concurrency state machine, cooldown/deadline values, uncertainty latch, reconnect, or recovery implementation. No live bridge/network/game/account/device test.


## Dispatch-time revalidation execution — Run 1 / Global Cycle 68 / Turn 1

- **Scope:** `CommandDispatchGate` validates the queued immutable receipt and exact command binding, grant expiry, current bridge-session generation, and current explicit target snapshot/freshness immediately before adapter invocation. `CommandAdmissionService.dispatchNext` is the public path; it removes one item from the bounded queue and invokes the gate. `pollNext` is package-private so external callers use the gated facade.
- **Receipt binding:** added a domain-separated, length-prefixed SHA-256 `commandBindingDigest` over schema version, command ID, command kind, target ID, target snapshot ID, target generation, and parameter digest. Queue admission and dispatch both compare it. It is an unkeyed integrity checksum, not authentication or consent proof.
- **TDD RED:** run 48830657075 failed as expected because `CommandDispatchGate` was absent; run 48831995350 failed as expected because the service-level `dispatchNext` path was absent. Exact blob checks passed before both compile failures.
- **Intermediate correction:** run 48831327130 failed compilation because `CommandAdmissionQueueTest` still used the old receipt constructor. No tests ran. The fixture and exact workflow pin were corrected; this was not counted as a RED gate.
- **TDD GREEN:** GitHub Actions run 48832204106 on exact commit `d682a943744f6ebdd428aa793d9f64270d162915` SUCCESS. Exact source/test/runner blob checks passed. Temurin Java 21.0.13+2; `javac -Xlint:all -Werror`; `java -ea`.
- **Results:** 44 target assertions / 10 scenarios; 1,088 grant assertions / 16 scenarios; 5 queue scenarios; 5 adapter scenarios; 62 typed-admission assertions / 7 scenarios; 42 dispatch-revalidation assertions / 8 scenarios. Raw output and all blob IDs retained in `tests/results/dispatch-revalidation-cycle68.txt`.
- **Denial guarantees:** receipt/intent mismatch, malformed digest, grant expiry at exact boundary, stale/unknown target, session mismatch, snapshot/session/clock provider failure all produce a rejection and zero adapter invocations. A valid command invokes exactly once. An adapter exception after invocation begins maps to UNCERTAIN and is not retried.
- **Open gates:** no session-wide uncertainty latch/recovery/reconnect state machine, one-in-flight concurrency enforcement, queue/transport deadline, cooldown policy, or full queue state-machine coverage. No live transport, network, bridge, game/account, or device test.


### Dispatch revalidation race hardening — Run 1 / Global Cycle 68 / Turn 1

- Added two race scenarios: grant expires while the snapshot provider is refreshing; bridge-session generation changes while the snapshot provider is refreshing.
- Initial race RED run 48833059967 demonstrated the first case was accepted because expiry was checked before the provider call. The gate was reordered: refresh/validate target first, then re-read session generation, then check grant expiry immediately before adapter invocation.
- Run 48833245397 caught a clock-error classification defect after that reorder: a clock exception inside target validation was mapped to TARGET_REJECTED. StopTargetValidator now returns TARGET_CLOCK_UNAVAILABLE; dispatch preserves CLOCK_UNAVAILABLE.
- Final exact-commit CI run 48833476239 on commit aabbbbe4abeb92120816e6522a8e749c2191376d SUCCESS; exact blob pins passed; dispatch suite now 50 assertions / 8 scenarios. Full suite: 44 target / 10, 1,088 grant / 16, 5 queue, 5 adapter, 62 admission / 7, 50 dispatch / 8.
- Residual race boundary: the bridge-session generation read and adapter invocation are not protected by a shared lifecycle lock. A session transition in the narrow interval after the final read and before adapter entry is not ruled out by this unit contract. A future adapter/session epoch check or lifecycle synchronization is required before a live transport implementation.
- The dispatch receipt digest is an unkeyed SHA-256 binding checksum. It detects accidental or structural intent/receipt substitution; it is not a trusted authenticator or proof of consent.


## User-requested repeatable test collection — Run 1 / Global Cycle 69

- Ledger: USER_REQUESTED_TESTS_LEDGER.md (append-only; stable URT-CORE and URT-RUN identifiers).
- Collector: scripts/Collect-CoreSafetyTestResults.ps1.
- Canonical command: pwsh -File scripts/Collect-CoreSafetyTestResults.ps1.
- Optional Git delivery: add -PushToGit. The script requires a clean starting worktree, branch community-development, and a matching origin; it stages only the timestamped report and ledger, commits normally, and pushes without force.
- Report: one timestamped Markdown file under tests/results/user-requested/ containing source commit, runner blob, runtime versions, exact command, complete stdout/stderr, exit code, and evidence boundary.
- Local-only mode writes the report and appends the ledger without committing/pushing. Push mode records the local report and ledger in one commit.
- Test execution for bootstrap: NOT_RUN. The GitHub connector can write/read repository files but cannot execute PowerShell in the user's Windows checkout.
- No email integration or recipient was assumed. Git is the canonical output transport; no mail credentials or personal data are collected.
- Acceptance: ledger and collector exist and are fetched back; first actual PowerShell execution remains pending user/local invocation.


## CORE-POL-009.a verification closeout — Run 1 / Global Cycle 71 / Core Turn 2

- Exact commit under test: `d47732d51409af3291d62f35ab17f2cab7fe1f46` (Java 21; workflow `Core Command Safety`).
- GitHub Actions run `48873252933`: SUCCESS. Exact blob identity verification: PASS. Complete canonical Java runner: PASS.
- New harness: `SessionUncertaintyLatchTest`; 28 assertions / 5 scenarios: uncertain outcome blocks ACTIVATE across targets after reconnect/service reconstruction; blocked admission does not consume its grant; explicit Stop remains available but cannot clear; definitive pre-delivery failure and API acknowledgement do not latch; adapter exception latches without retry; latch appearing during snapshot refresh blocks adapter invocation.
- Prior harnesses remain in the same canonical run: target validator 44/10; grant validator 1,088/16; queue 5 scenarios; adapter contract 5 scenarios; admission 62/7; dispatch gate 50/8.
- RED evidence: test-only commit `028459c6035e1cbec6402db84c7408a55f4364a3` workflow run `48872675455` failed at the complete-suite step after blob verification. Raw diagnostic unavailable; static source delta establishes missing API references before implementation.
- Evidence boundary: exact-commit CI unit/synthetic evidence only. No local PowerShell or Java execution; no live bridge, network, game/account, or device test.
- Next: CORE-POL-009.b explicit recovery state machine. Do not add an autonomous clear/reset method to the latch.

## CORE-POL-009.b verification closeout — Run 1 / Global Cycle 72 / Core Turn 1

- Exact commit: 390c7c1aa6d01e06f54b998958c23d20b849811f.
- Workflow: Core Command Safety, run 48882775860; job java-safety SUCCESS; exact committed Git blob identity step PASS; Java Temurin 21.0.13+2; command bash scripts/test-core-command-safety.sh; exit status 0.
- Recovery harness: 48 assertions / 12 scenarios. Coverage includes unlatched and same-session rejection; session-bound, fresh, structurally valid discovery; unavailable/stale/duplicate snapshots; missing/declined/throwing confirmation; multiple unresolved outcomes; only old-session queue cancellation; command-ID reservation after cancellation; repeated recovery; concurrent recovery; new uncertainty during recovery; session change during confirmation and final discovery refresh; snapshot expiry during confirmation; and retry after a declined attempt.
- Other harnesses: target 44 assertions / 10 scenarios; grants 1,088 / 16; queue 6 scenarios; adapter 5; admission 62 / 7; dispatch 50 / 8; latch 28 / 5.
- TDD RED: run 48879881520 (35 missing API compile errors); run 48881316967 (4 missing multi-outcome/session-bound API compile errors); run 48882640187 (final-discovery session-transition regression failed before the final session recheck). Intermediate run 48881733688 exposed fixture snapshots still bound to the old session; fixtures were corrected. Final exact-commit run 48882775860 PASS.
- Implementation boundaries: recovery checks snapshot bridge-session generation. The legacy four-argument DiscoverySnapshot constructor leaves generation -1 and is rejected for recovery. Actual UI callback and production snapshot-provider integration remain NOT_IMPLEMENTED. The admission/dispatch paths do not yet enforce the new snapshot session field; tracked as CORE-POL-009.c.
- Evidence class: exact-commit CI / synthetic unit tests only. No local Java or PowerShell run, live bridge, network, game/account, or device test.

