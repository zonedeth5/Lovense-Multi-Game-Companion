# Core Command Safety — Implementation Checklist

Statuses: NOT_STARTED, READY, IN_PROGRESS, BLOCKED, DONE_LOCALLY, SYNTHETICALLY_CHECKED, DEFERRED_TO_JOINT_VERIFICATION, ACCEPTED, REJECTED. This checklist is separate from the verification register.

## Tier 1 — Outcomes

- [ ] CORE-OUT-001 — Typed, versioned command intent and stable rejection semantics.
- [ ] CORE-OUT-002 — Explicit single-target validation and authorization boundary.
- [ ] CORE-OUT-003 — Fail-closed queue, Stop priority, uncertain-state recovery.
- [ ] CORE-OUT-004 — Adapter mapping and module compatibility.
- [ ] CORE-OUT-005 — Deterministic offline contract/regression tests and reproducible raw results.

## Tier 2 — Workstreams

### A. Contract and domain model
- [x] CORE-CON-001 — Define command kind, schema version, parameters, and immutable intent fields.
- [x] CORE-CON-002 — Define validated target identity, discovery generation, timestamp, expiry, and stale-target behavior.
- [x] CORE-CON-003 — Define authorization evidence and explicit user action binding.
- [x] CORE-CON-004 — Define Stop intent and Function Stop mapping; distinguish PatternV2 Stop.
- [x] CORE-CON-005 — Define Stop-only timeSec=0 sentinel; prohibit indefinite activation.
- [x] CORE-CON-006 — Define result states and stable rejection/error codes.

### B. Policy and state machine
- [x] CORE-POL-001 — Validate target exists in current discovery snapshot and is not wildcard/all-toy. (DONE_LOCALLY; synthetic tests recorded Cycle 39)
- [ ] CORE-POL-002 — Validate consent, command kind, intensity, finite duration, and parameter bounds.
- [ ] CORE-POL-003 — Enforce cooldown, duplicate suppression, bounded queue, and deterministic priority.
- [ ] CORE-POL-004 — Define uncertain delivery latch, block ordinary actuation, and manual recovery.
- [ ] CORE-POL-005 — Define disconnect, timeout, malformed response, and reconnect behavior.
- [x] CORE-POL-006 — Validate exact-action grant binding, finite monotonic expiry, and atomic single-use consumption via shared session replay registry. (DONE_LOCALLY / SYNTHETICALLY_CHECKED; Cycle 40; UI consent issuance not implemented.)

### C. Adapter and application boundary
- [ ] CORE-ADP-001 — Define transport-independent adapter interface and mock implementation.
- [ ] CORE-ADP-002 — Map approved intents to the one Lovense phone LAN bridge.
- [ ] CORE-ADP-003 — Ensure no module/UI path bypasses policy validation.
- [ ] CORE-ADP-004 — Preserve TLS chain and hostname validation; reject HTTP fallback.

### D. Offline tests and evaluation
- [x] CORE-TST-001 — Test missing, blank, unknown, stale, wildcard, and valid target IDs. (SYNTHETICALLY_CHECKED; 44 assertions, Cycle 39)
- [x] CORE-TST-002 — Test missing authorization and authorization/target mismatch. (SYNTHETICALLY_CHECKED; exact command/kind/target/snapshot/generation/parameter binding, expiry, replay, concurrent use, and shared-registry cases; Cycle 40)
- [ ] CORE-TST-003 — Test Stop sentinel accepted only for Stop; indefinite activation rejected.
- [ ] CORE-TST-004 — Test priority, queue capacity, duplicate suppression, and cooldown.
- [ ] CORE-TST-005 — Test timeout, disconnect, malformed response, and uncertain-state latch.
- [x] CORE-TST-006 — Retain exact commands, environment, raw output, and regression fixtures. (DONE_LOCALLY; Cycle 39 and Cycle 40 result records retained)

### E. Packaging, docs, and handoff
- [ ] CORE-DOC-001 — Document contract, integration boundary, failure states, and examples.
- [ ] CORE-DOC-002 — Document setup/configuration and safe diagnostics when implementation exists.
- [ ] CORE-DOC-003 — Maintain compatibility/versioning and module consumer guidance.
- [ ] CORE-DOC-004 — Update changelog, README, handoff, and known-gap register.

## Tier 3 — Bootstrap and execution records

- [x] CORE-BOOT-001 — Create objective workspace, governance copy, instructions, brief, foundation, checklist, source register, architecture contract, threat/policy records, test plan, and process map. Evidence: files committed and readback verified in Run 1 / Cycle 37.
- Historical completion reference — CORE-CON-004: typed Stop intent and explicit-target policy contract (shared queue TASK-CORE-001-A; completed Run 1 / Cycle 38).
- Historical completion reference — CORE-POL-001: target validator and deterministic offline tests (shared queue TASK-CORE-001-B; completed Run 1 / Cycle 39; exact readback pending).

## Execution record

| Date | Run/cycle | Item | Action/result | Evidence | Next |
|---|---|---|---|---|---|
| 2026-12-10 | Run 1 / Cycle 37 | CORE-BOOT-001 | Workspace docs initialized; final readback pending | NOT_RUN until fetch-back | Validate every path, then update statuses |


### TASK-CORE-001-A execution — 2026-12-10

- Status: DONE_LOCALLY for contract definition only.
- Artifact: architecture/contracts/COMMAND_INTENT_CONTRACT.md v1.0; typed command kinds, immutable intent fields, explicit target/snapshot semantics, exact-action single-use authorization, monotonic expiry, bounded scheduling/pre-emption, Function Stop mapping, result/rejection taxonomy, uncertainty latch, and manual recovery defined.
- Evidence: repository document write committed; exact readback still required before final persistence claim.
- Deferred: numerical freshness/authorization/deadline policy values and adapter cancellation capability require implementation review/evidence; validator and deterministic offline tests belong to TASK-CORE-001-B.
- No code, build, test, simulation, device command, live-game/account action, or physical verification performed.


### TASK-CORE-001-A final verification — 2026-12-10

- Supersedes the earlier provisional note above that said exact readback was still required.
- Contract v1.0 was fetched back from community-development; blob SHA 83ac1aba98792917e055e102050ce4b3537ea147. The contract contains the defined intent schema, target freshness, authorization, Stop mapping, queue/pre-emption, result/rejection, and uncertain-recovery sections.
- Handoff fetched back; it records TASK-CORE-001-A COMPLETE and TASK-CORE-001-B READY.
- Queue fetched back; active-task table records TASK-CORE-001-A COMPLETE and TASK-CORE-001-B READY.
- Module primary governance fetched back; append-only Cycle 38 record is present.
- Root YAML footer fetched back; cycle 38 and next task TASK-CORE-001-B are present.
- Evidence: repository persistence/readback VERIFIED. Implementation, build, tests, simulation, device commands, and physical/live verification NOT_RUN.


### TASK-CORE-001-B execution — 2026-12-10

- Status: DONE_LOCALLY / SYNTHETICALLY_CHECKED for explicit target validation only.
- Implementation: `src/main/java/domain/command/StopTargetValidator.java`; exact single target, current snapshot ID/generation, unique membership, canonical/non-wildcard ID, and monotonic freshness checks.
- Tests: `src/test/java/domain/command/StopTargetValidatorTest.java`; 44 assertions across 10 deterministic scenarios.
- Runner: `scripts/test-core-command-safety.sh`; dependency-free JDK runner with compiler warnings treated as errors.
- Raw results: `tests/results/target-validator-cycle39-red.stderr`, `target-validator-cycle39-wildcard-red.stderr`, and `target-validator-cycle39-green.txt`.
- Freshness policy: default 5 seconds, exclusive expiry; implementation policy only, not an API guarantee or empirically validated safety threshold.
- Not covered: authorization grant lifetime, queue/transport deadlines, admission-to-adapter integration, physical device behavior, and live-game/account behavior.
- Evidence: local isolated Java 21 execution exit 0; GitHub persistence/readback to be recorded after final fetch-back.


### TASK-CORE-001-B final repository verification — 2026-12-10

- The Cycle 39 validator, test, runner, raw result files, test plan, checklist, handoff, module governance, process ledger, queue, and root footer were fetched back from `community-development`.
- Code/test/runner blob hashes match the exact locally executed files.
- Local Java 21 offline suite: exit 0; 44 assertions across 10 scenarios; stderr empty.
- Status: TASK-CORE-001-B COMPLETE; parent TASK-CORE-001 PARTIALLY_COMPLETE; next TASK-CORE-001-C.


### TASK-CORE-001-C execution — 2026-12-10

- Status: DONE_LOCALLY / SYNTHETICALLY_CHECKED for the transport-independent authorization grant validator and in-process replay registry.
- Implementation: `src/main/java/domain/command/AuthorizationGrantValidator.java`.
- Tests: `src/test/java/domain/command/AuthorizationGrantValidatorTest.java`; 1,088 assertions across 16 deterministic scenarios in the isolated Java 21 harness.
- Exact binding: schema v1, command ID, command kind, target toy ID, discovery snapshot ID and generation, SHA-256 parameter digest, grant ID, action nonce, user-action ID, issue instant, and expiry instant.
- Lifetime: 5-second default, exclusive expiry, monotonic clock; policy choice only, not an externally established safe value.
- Replay: explicit shared session-scoped `ReplayRegistry`, synchronized single-use consumption across validator instances, 1,024-entry live-grant bound, expired-entry pruning, fail closed on capacity or clock regression.
- Digest: domain-separated SHA-256 checksum for deterministic field binding; unkeyed and not proof of consent or grant authenticity.
- TDD evidence: missing-class compile red; missing shared-registry compile red; cross-validator clock-regression behavior red; final isolated harness green.
- Evidence limitation: local container had no repository checkout/network egress. Local Java harness was reconstructed from the reviewed branch source/test behavior; exact branch checkout build not run. No device/live testing.
- Not covered: trusted UI grant issuance, durable/multi-process replay state, admission/scheduler integration, adapter dispatch, physical device behavior, or live-game/account behavior.

### TASK-CORE-001-C final checklist state — 2026-12-10

- CORE-POL-006 and CORE-TST-002 are marked checked for offline grant validation only.
- CORE-POL-002 remains open because broader consent/parameter policy and safety bounds are not complete.
- Parent TASK-CORE-001 remains PARTIALLY_COMPLETE; TASK-CORE-001-D is the next bounded task.


### TASK-CORE-001-C final repository verification — 2026-12-10

- Fetch-back VERIFIED for all 17 Cycle 40 changed paths, including the new research claim ledger entry and all four test-result records.
- Required content checks passed for exact grant binding, digest binding of issue/expiry, shared replay registry, global monotonic clock guard, test entry point, research sources, Merkle process candidate, queue state, and footer next-task pointer.
- Local Java 21 isolated harness: 44 target assertions / 10 scenarios and 1,088 grant assertions / 16 scenarios passed with `-Xlint:all -Werror`; exact byte-identical branch checkout build remains NOT_RUN.
- TASK-CORE-001-C COMPLETE; parent TASK-CORE-001 PARTIALLY_COMPLETE; TASK-CORE-001-D READY.


### Scheduler expansion — TASK-CORE-001-D (Run 1 / Cycle 46)

- [x] CORE-CON-007 — Define scheduler lifecycle, admission receipt, dispatch-time revalidation, bounded queue, Stop priority/pre-emption, adapter outcome taxonomy, uncertainty latch, and recovery. Artifact: `architecture/COMMAND_SCHEDULER_DESIGN.md` v1.0; design only.
- [x] CORE-POL-007 — Implement typed scheduler admission with target and single-use authorization gates. (DONE_LOCALLY / SYNTHETICALLY_CHECKED; Global Cycle 67; exact target + single-use grant + immutable receipt)
- [ ] CORE-POL-008 — Implement dispatch-time receipt/target revalidation, queue ordering/capacity, Stop pre-emption, duplicate suppression, cooldown, and deadline handling.
- [x] CORE-POL-008.a — Add service-enforced dispatch gate: verify full intent/receipt binding, exclusive grant expiry, current target snapshot/freshness, and bridge-session generation immediately before typed adapter invocation; fail closed without adapter call. DONE_LOCALLY / SYNTHETICALLY_CHECKED; CI 48833476239; 50 assertions / 8 scenarios; expiry/session recheck after discovery refresh.
- [ ] CORE-POL-009 — Implement uncertain-delivery latch, reconnect behavior, and explicit user recovery state machine.
- [x] CORE-POL-009.a — Add monotonic shared session uncertainty latch; block ACTIVATE across targets at admission/dispatch; preserve explicit Stop; reconnect does not clear. SYNTHETICALLY_CHECKED; CI 48873252933; 28 assertions / 5 scenarios.
- [x] CORE-POL-009.b — Implement explicit user recovery state machine: re-established session, fresh session-bound discovery, stale prior-session queue cancellation, presentation of every unresolved outcome, and explicit user approval before clearing; offline mocks only. DONE_LOCALLY / SYNTHETICALLY_CHECKED; 48 assertions / 12 scenarios; exact-commit CI 48882775860.
- [ ] CORE-POL-009.c — Bind discovery snapshot session generation at admission and dispatch; reject unbound/stale session snapshots before grant consumption and adapter entry. Offline mocks only.
- [x] CORE-ADP-005 — Define typed adapter interface and normalized mock transport outcomes; no live device path. (DONE_LOCALLY / SYNTHETICALLY_CHECKED; Cycle 62; 5 contract scenarios; CI run 48809713503)
- [ ] CORE-TST-007 — Add deterministic scheduler state-machine tests and retained raw results.
- [ ] CORE-TST-008 — Add concurrency/capacity/one-in-flight regression tests.
- [x] CORE-TST-012 — Add deterministic typed-admission integration tests for target freshness, exact grant binding/expiry/replay, provider/session failure, receipt binding, and queue-capacity grant preservation. (62 assertions / 7 scenarios; exact-commit CI PASS)

Execution record: Run 1 / Cycle 46 design defined; no Java scheduler code or scheduler test executed. Cooldown and timeout policy values remain unresolved.



### TASK-CORE-001-D adapter contract slice — Run 1 / Cycle 62

- Historical completion reference — CORE-ADP-005: added transport-neutral `CommandAdapter` with typed `DeliveryState` values `DEFINITELY_NOT_SENT`, `API_ACKNOWLEDGED`, and `UNCERTAIN`; outcome codes are constrained and `PHYSICALLY_STOPPED` is rejected in every state.
- [x] CORE-TST-011 — Add deterministic adapter contract tests for typed-intent pass-through, definite pre-delivery failure, API-only acknowledgement, ambiguous delivery, and invalid/reserved outcome codes. Five scenarios passed locally and in GitHub Actions run 48809713503.
- Evidence: OpenJDK 21.0.12.1 local isolated harness; `javac -Xlint:all -Werror`; exit 0; exact committed source/test blob identities checked by workflow; no live transport.
- Scope: interface only; no scheduler dispatch wiring, JSON mapping, Lovense adapter implementation, or physical-device claim.
### TASK-CORE-001-D implementation slice — Run 1 / Cycle 47

- [x] CORE-POL-010 — Implement transport-independent typed admission queue with immutable admission receipt boundary, pending capacity 32, FIFO within priority, duplicate-ID reservation, and same-target queued activation pre-emption by an authorized Stop. Status: DONE_LOCALLY.
- [x] CORE-TST-009 — Add deterministic offline queue tests for same-target pre-emption, cross-target FIFO preservation, capacity 32/33rd rejection, duplicate reservation after dequeue, policy denial, and signed monotonic expiry representation. Status: SYNTHETICALLY_CHECKED against exact committed source/test bytes; 5 scenarios passed in Cycle 48.\n- [ ] CORE-TST-010 — Run the full repository core-safety test runner against an exact branch checkout; retain exact hashes and raw output. Status: NOT_RUN; shallow clone blocked by container DNS/egress failure.
- Evidence: OpenJDK 21.0.12.1; `javac -Xlint:all -Werror`; focused harness only. RED, GREEN, and mutation outputs retained in `tests/results/command-admission-queue-cycle47-*.txt`.
- Scope limitation: CORE-POL-007/008/009, CORE-ADP-005, CORE-TST-007/008 remain open. The injected policy boundary is not yet wired to existing target/grant validators. Dispatch-time checks, adapter serialization, uncertainty, reconnect, recovery, cooldown, and deadlines remain NOT_RUN.
- No device, bridge, game, or account operation.


### Cycle 47 verification qualification

The focused 5-scenario harness passed on a locally reconstructed source/test pair. GitHub fetch-back blob IDs did not match the local Git-blob hashes (source local `f6d617c37d4cc2608cfd15a3e186964b627e8922` vs fetched `51b6a5036d9d73c34b19565954250f197821b62d`; test local `cd1324a5584925b49d4c9294c4f3615bf4e4ebde` vs fetched `4ead0d04d4832e69ba72008e15f50f97d35a2669`). Therefore the committed branch files have not yet been proven byte-identical to the executed pair. CORE-TST-009 remains unchecked pending a byte-identical checkout and full runner execution.


### Cycle 48 exact-byte verification correction

The Cycle 47 qualification is superseded for CORE-TST-009: in Cycle 48, the exact fetched source/test contents were staged in the isolated container; `git hash-object` returned the exact GitHub blob IDs (source `51b6a5036d9d73c34b19565954250f197821b62d`; test `4ead0d04d4832e69ba72008e15f50f97d35a2669`). `javac -Xlint:all -Werror` and the 5-scenario test main passed. Raw output: `tests/results/command-admission-queue-cycle48-exact-byte-green.txt`. CORE-TST-010 remains unchecked because the complete repository runner could not be run without the remaining checkout files; `git clone` failed with `Could not resolve host: github.com`.

### Cycle 50 — exact-commit CI verification

- Added `.github/workflows/core-command-safety.yml` (commit `8837a3f24859ce453ee5be793dbcbc24cef3f407`) to execute the existing repository runner unchanged and separately invoke `CommandAdmissionQueueTest` on Java 21.
- GitHub Actions run `48696121830`, workflow `Core Command Safety`, run number 1, completed with conclusion `success` against exact triggering commit `8837a3f24859ce453ee5be793dbcbc24cef3f407`.
- Environment: Ubuntu 26.04 runner; Temurin Java `21.0.13+2`.
- Existing `scripts/test-core-command-safety.sh`: PASS; `StopTargetValidatorTest`: 44 assertions across 10 scenarios; `AuthorizationGrantValidatorTest`: 1,088 assertions across 16 scenarios.
- Separate queue harness: PASS; 5 scheduler admission queue scenarios.
- Workflow log confirms checkout at exact triggering commit, successful compile with `javac -Xlint:all -Werror`, and successful completion of both test steps. No live game, account, bridge, or device behavior was exercised.
- Follow-up hardening: commit `8130e4b282c0ecca04c3f0e40979ef9c773e3cbc` adds explicit `git hash-object` checks for all three production classes, all three test classes, and the runner script against the known GitHub blob IDs. This follow-up commit's CI run is pending verification; do not attribute the blob-check step to run `48696121830`.
- The existing runner still omits `CommandAdmissionQueueTest`; the workflow compensates by running it as a separate explicit step. Changing the canonical script is deferred until a separate scoped test-runner change is reviewed.

### Cycle 50 verification correction

- [x] CORE-TST-010 — Full committed-branch core-safety runner executed in GitHub Actions on exact commit; 44 target assertions / 10 scenarios and 1,088 authorization assertions / 16 scenarios passed; separate queue harness passed 5 scenarios. Follow-up CI run verified all seven source/test/runner Git blob identities using `git hash-object`. Runs: `48696121830` and `48696192165`; commits: `8837a3f24859ce453ee5be793dbcbc24cef3f407` and `8130e4b282c0ecca04c3f0e40979ef9c773e3cbc`. Scope: offline Java harnesses only; no live/device behavior.
- Next implementation checklist slice: actual target/grant validator wiring; dispatch-time receipt/expiry/target/session/uncertainty checks; serialized typed mock adapter; one-in-flight and uncertain-delivery recovery tests.

### Recursive checklist and artifact-integrity audit — Run 1 / Cycle 62 / Turn 2

- **Result:** PASS_WITH_OPEN_WORK.
- **Checklist:** 46 checkbox rows; 21 checked; 25 open. All five Tier-1 outcome parents remain unchecked because required implementation/acceptance descendants remain open. No checked outcome parent has open descendants.
- **Stable-ID review:** repeated references found for CORE-CON-004 and CORE-POL-001 in the historical Tier-3 recap, and CORE-ADP-005 in this cycle's execution record. These are repeated references to existing IDs, not new competing IDs; no new duplicate ID was introduced. No orphan task child was found in the inspected scheduler subtree.
- **Scheduler closure:** CORE-ADP-005 is checked with exact source/test and CI evidence. CORE-POL-007/008/009 and CORE-TST-007/008 remain open; TASK-CORE-001-D remains CLAIMED / PARTIALLY_COMPLETE; parent TASK-CORE-001 remains PARTIALLY_COMPLETE.
- **Queue:** TASK-CORE-MEASURE-001 is present with dependencies on TASK-CORE-001-D and TASK-CORE-002; it is deferred until scheduler and shared bridge contract exist.
- **Artifact integrity:** adapter blob 86a0a567f60002a191c2f4d4ac40541860d04987; test blob 9a82e8d8461ecb4692ae2c696947361baa6f86dc; RED result blob fd030836844c5978f5956976aa096b56144c75c8; GREEN result blob 4615a2fc7f3c243a102b5b7cf8f533ad5961e4ca. CI workflow, queue, handoff, test plan, module governance, and architecture audit ledger fetched back with expected markers.
- **Branch correction:** first audit-ledger append was mis-targeted to default `main`; an additive erratum was fetched back on `main`, and the authoritative audit record is present on `community-development`. No implementation files were copied to `main`.
- **Evidence boundary:** repository readback VERIFIED; local Java harness 5/5 and CI run 48809713503 SUCCESS; no live transport, bridge, game/account, or device verification.
- **Next:** CORE-POL-007. Preserve all open parent outcomes and unresolved dispatch/recovery work.


### TASK-CORE-001-D typed admission slice — Run 1 / Global Cycle 67 / Turn 1

- **CORE-POL-007 implementation record:** Added `ValidatedAdmissionPolicy` and `CommandAdmissionService`; admission maps ACTIVATE/FUNCTION_STOP to exact grant kinds, validates the current explicit target against a discovery snapshot, rejects invalid bridge-session generations, atomically consumes the exact-action grant once, and returns an immutable receipt binding command ID, grant ID/digest, target snapshot/generation, grant expiry, and bridge-session generation.
- **CORE-TST-012 test record:** Added seven deterministic offline scenarios (62 assertions): valid Stop receipt; activation-kind binding and mismatch rejection; stale/unknown target rejection without grant consumption; unavailable snapshot/invalid session fail-closed behavior; replay rejection across service instances; missing/expired grants; queue-full rejection without consuming the grant.
- [x] Queue safety refinement — queue capacity is preflighted before invoking the one-shot admission policy; same-target Stop pre-emption is calculated before authorization but applied only after authorization succeeds. This prevents full-queue rejection from consuming a grant or pre-empting queued activations.
- **RED:** GitHub Actions run 48821519020 failed as expected because `CommandAdmissionService` did not yet exist; the compile error identified the missing class. This is the test-first RED result.
- **GREEN:** GitHub Actions run 48822727277 SUCCESS on commit 7341b88850c4e6d8f4e7ba37d29ec5f0d4278d3e; exact Git blob identity checks passed; 44 target assertions / 10 scenarios, 1,088 grant assertions / 16 scenarios, 5 queue scenarios, 5 adapter scenarios, and 62 typed-admission assertions / 7 scenarios all passed.
- **Verification limitation:** CI compiled and executed exact committed branch sources on Temurin Java 21.0.13+2; no separate local/container Java run was performed this turn. No live bridge, network, game/account, or device behavior.
- **Not included:** dispatch-time revalidation, adapter dispatch wiring, one-in-flight serialization, cooldown/deadline numerical policy, uncertain-delivery latch, reconnect, and user recovery; these remain open.


### Recursive checklist audit — Run 1 / Global Cycle 67 / Turn 1

- **Result:** PASS_WITH_OPEN_WORK.
- **Checkbox inventory:** 45 task rows; 21 checked; 24 open.
- **Stable IDs:** no duplicate checkbox IDs after historical completion references were normalized to narrative bullets; stable task history and completion details remain preserved.
- **Parent/child integrity:** all five Tier-1 outcome parents remain open; no checked outcome parent has open descendants. No orphan child found in the inspected CORE-001-D scheduler subtree.
- **Current task:** CORE-POL-007 and CORE-TST-012 checked; CORE-POL-008/009 and CORE-TST-007/008 remain open. TASK-CORE-001-D and parent TASK-CORE-001 remain PARTIALLY_COMPLETE.
- **Next:** CORE-POL-008 dispatch-time revalidation; offline mock only.


### Dispatch revalidation slice — Run 1 / Global Cycle 68 / Turn 1

- **CORE-POL-008.a COMPLETE_LOCALLY / SYNTHETICALLY_CHECKED:** Added `CommandDispatchGate`, integrated through `CommandAdmissionService.dispatchNext`. Dispatch validates exact command/receipt binding, grant expiry, bridge-session generation, and fresh current explicit target immediately before adapter invocation. The one-shot grant is not consumed again.
- **Receipt hardening:** admission receipt now carries a domain-separated, length-prefixed SHA-256 digest of all intent fields, including kind and parameters; queue and dispatch reject substitution. This is an unkeyed binding checksum, not an authenticator or proof of consent.
- **Tests:** `CommandDispatchGateTest` added to the canonical runner; 42 assertions / 8 scenarios. Denials for receipt mismatch, malformed digest, expiry, stale/unknown target, session mismatch, and provider/clock failures all show zero adapter calls; valid dispatch exactly once; adapter exception becomes UNCERTAIN without retry.
- **Evidence:** RED runs 48830657075 (missing gate) and 48831995350 (missing service facade); intermediate test-fixture compile correction run 48831327130 recorded separately; GREEN run 48832204106 exact commit `d682a943744f6ebdd428aa793d9f64270d162915` SUCCESS. Raw output: `tests/results/dispatch-revalidation-cycle68.txt`.
- **Parent remains open:** CORE-POL-008 still includes queue ordering/Stop pre-emption/dedup/cooldown/deadline completion. CORE-POL-009 uncertain latch/reconnect/recovery and CORE-TST-007/008 broader state-machine/concurrency tests remain open. TASK-CORE-001-D remains PARTIALLY_COMPLETE.
- **Safety:** no live bridge/network/game/account/device operation; no actuation.

- **Race-hardening supplement:** added expiry-during-snapshot-refresh and session-change-during-snapshot-refresh regressions. Run 48833059967 exposed the expiry-order defect; run 48833245397 exposed clock-error misclassification; final run 48833476239 passed all suites with 50 dispatch assertions / 8 scenarios. Residual session-transition/adapter-entry atomicity remains unproven and requires a future lifecycle lock or adapter epoch check.


### Recursive checklist audit — Run 1 / Global Cycle 68 / Turn 1

- **Result:** PASS_WITH_OPEN_WORK.
- **Checkbox inventory:** 46 task rows; 22 checked; 24 open.
- **Stable IDs:** no duplicate checkbox IDs.
- **Parent/child integrity:** all five Tier-1 outcome parents remain open; no checked outcome parent has open descendants. No orphan child found in the inspected TASK-CORE-001-D subtree.
- **Current task:** CORE-POL-008.a checked and verified; parent CORE-POL-008 remains open for unresolved cooldown/deadline scope. CORE-POL-009 and CORE-TST-007/008 remain open. TASK-CORE-001-D and TASK-CORE-001 remain PARTIALLY_COMPLETE.
- **Next:** CORE-POL-009.a session-wide uncertainty latch; offline mock only.


### User-requested test collection tooling — Run 1 / Global Cycle 69

- [x] CORE-TST-013 — Create append-only user-requested test ledger and unified PowerShell collector for the canonical offline Java suite. Artifacts: tests/USER_REQUESTED_TESTS_LEDGER.md and scripts/Collect-CoreSafetyTestResults.ps1. Exact repository readback verified.
- Evidence status: DONE_LOCALLY for documentation/tooling artifacts only; PowerShell execution and collector self-test NOT_RUN. This checkbox does not mean the Java suite passed.
- Git delivery mode: optional -PushToGit; clean worktree, expected branch, matching origin, scoped staging, normal commit and non-force push.
- Next: user runs the collector from a local checkout; review first raw output and fix any Windows/PowerShell compatibility issues before marking collector operational.


### CORE-POL-009.a execution record — Run 1 / Global Cycle 71 / Core Turn 2

- Status: DONE_LOCALLY / SYNTHETICALLY_CHECKED; exact-commit Java 21 CI run 48873252933 SUCCESS.
- New latch harness: 28 assertions across 5 scenarios. Full prior core safety suite also passed; exact committed Git blob identities passed before compilation.
- Evidence: test `src/test/java/domain/command/SessionUncertaintyLatchTest.java`; workflow run https://github.com/zonedeth5/Lovense-Multi-Game-Companion/actions/runs/48873252933.
- Limits: no live transport, bridge, game/account, device, explicit recovery UI, durable restart persistence, or one-in-flight concurrency verification.

### CORE-POL-009.b execution record — Run 1 / Global Cycle 72 / Core Turn 1

- Status: DONE_LOCALLY / SYNTHETICALLY_CHECKED for the core recovery coordinator; actual UI/provider integration remains DEFERRED.
- State machine: CLEAR → LATCHED → RECOVERING → CLEAR only after all gates pass; failure returns to LATCHED. A new uncertain delivery during RECOVERING re-latches and defeats the final compare-and-set.
- Unresolved outcomes: latch retains all distinct unresolved command summaries; the confirmation callback receives the complete immutable list. The user-facing summary omits target IDs.
- Recovery gates: all source session generations must differ from the current generation; discovery snapshot must be fresh, structurally valid, and explicitly bound to the current bridge session; trusted UI callback must present all outcomes and return true only after deliberate user approval; stale prior-session pending commands are cancelled while current-session work remains; duplicate command IDs stay reserved.
- Race checks: session and snapshot are revalidated after user confirmation and again after synchronized queue cancellation. New uncertainty, session change, or snapshot expiry prevents latch clear.
- Tests: 48 recovery assertions / 12 scenarios; queue suite now 6 scenarios. Exact-commit Java 21 CI run 48882775860 SUCCESS; exact Git blob manifest PASS. Full canonical suite: target 44/10; grants 1,088/16; queue 6 scenarios; adapter 5; admission 62/7; dispatch 50/8; latch 28/5; recovery 48/12.
- TDD evidence: test-first run 48879881520 failed with missing recovery APIs (35 compiler errors); second test-first run 48881316967 failed with missing multi-outcome/session-bound APIs (4 compiler errors); final-session-refresh race test run 48882640187 failed as intended before the final session recheck; final run 48882775860 passed. Intermediate run 48881733688 exposed stale test fixtures after the new session-binding requirement; fixture generation alignment was corrected before final verification.
- Integration requirements: the production snapshot provider must use the five-argument DiscoverySnapshot constructor and supply its bridge-session generation; the legacy four-argument constructor sets -1 and recovery rejects it. A trusted UI must implement ExplicitUserConfirmation; no UI is wired in this slice. Reconstructed service facades must share both latch and queue to cancel retained pending work.
- Open risks: no durable process-restart persistence; no one-in-flight enforcement; unresolved-outcome list has no explicit cap while dispatch concurrency is unbounded; a narrow session transition after the final generation read and before the latch CAS still needs lifecycle synchronization/adapter epoch validation. Admission/dispatch snapshot-session binding is CORE-POL-009.c.
- Safety: offline synthetic fixtures only; no live bridge, network, game/account, or device operation.



### CORE-POL-009.c decomposition — Run 1 / Global Cycle 81

- [ ] CORE-POL-009.c.a — Compare discovery snapshot bridge-session generation to the current bridge session at admission before grant consumption; add legacy/unbound and mismatch regressions proving the grant remains usable after rejection.
- [ ] CORE-POL-009.c.b — Compare fetched snapshot bridge-session generation to the receipt/current session at dispatch before adapter invocation; add unbound/mismatch zero-adapter-call regressions and a matching-session positive case. Depends on CORE-POL-009.c.a.
- Status: CORE-POL-009.c PARTIALLY_COMPLETE; static defect review only. Implementation and test execution NOT_RUN.


### Cycle 82 — CORE-POL-009.c.a

- [ ] CORE-POL-009.c.a — admission-time snapshot/session equality guard and grant-preservation regressions. **PARTIALLY_COMPLETE; CI_PENDING.**
- Production change: `ValidatedAdmissionPolicy.admit` now rejects a discovery snapshot whose `bridgeSessionGeneration` differs from the current bridge-session generation, before target authorization and single-use grant consumption.
- Regression: added a single scenario covering legacy/unbound snapshot rejection, mismatched-session rejection, and successful use of the same grant after both rejections with a matching snapshot.
- Exact GitHub blobs: production `6882b903fbc52c067f6185027d15fb5899e54a9f`; test `c81a14f53bedbe3dca2b573e50fe837577d49115`; CI workflow pins both.
- GitHub Actions run `49073259272` / run 63 was observed QUEUED against commit `698878cc184b24e5f88e9f6a6cfa2f02aa277025`; result NOT_YET_AVAILABLE. No local build/test executed.
- No live bridge, network, game/account, or device operation. CORE-POL-009.c.b remains blocked pending this item’s exact-commit CI result.


### Cycle 82 CI correction — fixture session binding

- Initial exact-commit CI run 49073259272 FAILED in the complete core suite; blob verification and Java setup passed, suite step failed. Connector job metadata did not expose the failing assertion/log excerpt.
- Static review identified a likely fixture migration defect: positive legacy fixtures used the four-argument unbound snapshot constructor and now correctly failed the new admission equality check. This diagnosis is INFERRED from the changed contract and fixture source, not a retrieved CI assertion.
- Updated the shared fixture helper to bind each synthetic discovery snapshot to the fixture's current session generation. The dedicated negative regression still directly exercises unbound and mismatched snapshots, then reuses the same grant with a matching snapshot.
- Updated test blob: `ae4b3439fe0cd9adb0c7e68d3dad98b66c2287c6`; workflow blob: `b42525a187a1a0709217f217ab0de8add7165bff`.
- Follow-up exact-commit CI run 49073344907 was IN_PROGRESS at last observation; run 49073339561 is an intermediate commit with the prior workflow pin and is not the final acceptance run.
- Status remains PARTIALLY_COMPLETE until run 49073344907 completes successfully.


### Cycle 82 final CI disposition

- Follow-up exact-commit run `49073344907` completed **FAILURE** against `0ce0537088da2dbba69dc5cc583f9f4360302f93`.
- Job metadata confirms blob identity verification PASS and Java 21 setup PASS; the complete core safety suite step FAILED. The connector returned no job logs or assertion detail.
- The fixture migration is committed and read back, but its sufficiency is NOT_VERIFIED. Do not mark CORE-POL-009.c.a complete and do not unblock child B.
- **Next bounded action:** obtain the exact failed test output for run 49073344907 or reproduce the full runner from exact committed blobs; identify the failing assertion before making another code change.


### Cycle 83 — CORE-POL-009.c.a CI failure diagnosis
- Supporting diagnostic task TASK-CORE-001-D-SESSION-SNAPSHOT-A-DIAG-001 completed by Checklist Worker 02; no duplicate claim on active implementation child A.
- Exact run 49073344907, job 150951704425, failed at CommandAdmissionServiceTest.consumesExactGrantOnceAcrossAdmissionServiceInstances, line 135.
- Cause VERIFIED from CI log plus committed source: this positive test uses snapshot(now, "toy-A"); the helper at line 196 still calls the legacy four-argument DiscoverySnapshot constructor, producing session generation -1 against service generation 11.
- Previous fixture migration did not cover this shared helper. Minimal correction: session-bind the helper and audit all positive call sites; preserve explicit unbound/mismatch negative cases.
- Child A remains CLAIMED / PARTIALLY_COMPLETE pending exact-commit CI success. Child B remains BLOCKED. No local reproduction or new test pass claimed.


## User-authorized focus-pair execution plan — 2026-12-14

This section is additive. Existing checklist IDs, ordering, checked states, and evidence records remain unchanged.

**Assigned worker:** Checklist Worker 01 — shared core app/command safety only.

**Pair A — session-bound snapshot admission (TASK-CORE-001-D-SESSION-SNAPSHOT-A)**
**Pair B — dispatch-time session/snapshot revalidation (TASK-CORE-001-D-SESSION-SNAPSHOT-B)**

Pair-level acceptance is conjunctive:
- [ ] CORE-PAIR-SESSION-001.a A's exact-commit CI failure is reproduced/diagnosed and the minimal test-fixture correction is verified; do not speculate.
- [ ] CORE-PAIR-SESSION-001.b Admission rejects unbound/stale/mismatched snapshots before consuming an authorization grant.
- [ ] CORE-PAIR-SESSION-001.c Dispatch rejects snapshot/receipt/current-session mismatch before adapter entry, with zero adapter calls.
- [ ] CORE-PAIR-SESSION-001.d Matching session dispatches once with the same valid grant and explicit target.
- [ ] CORE-PAIR-SESSION-001.e Cross-feature tests cover generation rollover, reconnect, concurrency, replay, and service reconstruction.
- [ ] CORE-PAIR-SESSION-001.f Full core regression suite and exact-commit CI pass; retain raw diagnostics and commit identities.
- [ ] CORE-PAIR-SESSION-001.g Complete pair-level recursive audit; live bridge/device behavior remains deferred to joint user-approved verification.

**One-claim-per-turn knowledge intake:** Each completed turn appends exactly one claim or explicit NO_NEW_CLAIM record to ledgers/KNOWLEDGE_APPLICATION_LEDGER.md. No promotion from synthetic tests alone.

**One bounded slice per turn:** A turn may advance A, B, or their interface, but must record the impact on the paired invariant.

## Recursive focus-pair checklist audit — Run 2 / Global Cycle 93 / Turn 1

- **Audit ID:** CHK-AUDIT-2026-12-14-CORE-CYCLE93-TURN1-001.
- **Result:** PASS_WITH_OPEN_WORK.
- **Scope:** Primary checklist tree through Tier 3, including new focus-pair acceptance rows; execution-history references after the Execution record section are excluded from stable-ID uniqueness counting.
- **Primary tree counts:** 32 checkbox rows; 12 checked; 20 unchecked.
- **Stable IDs:** no duplicate IDs in the primary tree; no checkbox row without a stable ID.
- **Parent consistency:** no checked parent has an unchecked descendant; no orphan child detected in the primary tree.
- **New focus-pair children:** CORE-PAIR-SESSION-001.a–.g all intentionally unchecked; core outcome/scheduler work remains open.
- **Knowledge ledger:** initialized; no claim imported this turn; Worker 01 must append one claim or explicit NO_NEW_CLAIM per completed turn.
- **Module status:** NOT_COMPLETE; current CI correction, dispatch integration, UI issuance, durable persistence, and joint live/device verification remain open as recorded.
- **Next bounded task:** continue Worker 01's active TASK-CORE-001-D-SESSION-SNAPSHOT-A claim; diagnose/correct the exact positive-fixture failure and rerun exact-commit CI before child B.
