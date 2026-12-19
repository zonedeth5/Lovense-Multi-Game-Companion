# Stage 8 — Minimal architecture adaptation proposal

- **Run / cycle / turn:** Run 6 / Global Cycle 172 / Overwatch Module Cycle 171 / Turn 1.
- **Stage:** 8 of 9 — architecture adaptation.
- **Task:** TASK-OW2-TEST-002-REPLAY-DIFF-001 / OW2-TEST-003.a.
- **Worker:** MOD-OW2 / ChatGPT Manual Integrated Coding Agent.
- **Opening evidence:** constitution v1.3 blob 30997c74d967e44928452b6bff6d5010cd786617; Atomic Read Map blob 396e6f9b7ff7964eac54d8db387843f285ed03ca; Shared Agent Knowledge blob b63ffadb53103c01e994f091a1a98a6c5604b5be; Stage 7 report blob 5cc579291693be965d7cd1e04d82fd024a793e9e; comparator blob 5ceee9033973ed8f0cb54c231999e13dea294d27; focused tests blob 6658e19af610c31c38ab006488430dacaff17606.
- **Sign-in:** SIGNIN-2026-12-16-CHATGPT-MOD-OW2-RUN6-CYCLE172-TURN1-001.
- **Issue preflight:** OW2-PTR-TASK-OW2-TEST-002-REPLAY-DIFF-001; fresh receipt appended to ISSUE_BLOCKER_POINTERS.md. Decision PROCEED_WITH_LIMITS for a documentary/test-architecture proposal only.

## 1. Proposed smallest adaptation

Keep the production/runtime architecture unchanged. Preserve the current pure, event-ID keyed comparator as the single comparison boundary and express ADAPT-OW2-035 as a **test-only contract layer** around that existing function:

1. Keep direct expected-output tests as the primary oracle.
2. Add the minimal P0 metamorphic cases at the existing comparator call boundary: non-empty identity (MR-1), direction reversal with exact swapped added/removed and changed snapshots (MR-2), and a valid serialization-distinct field mutation with exact before/after snapshots (MR-4).
3. Reuse a small deterministic fixture builder for valid JSON-safe inputs and keep each law's preconditions explicit in the test name/docstring or adjacent case table.
4. Keep MR-3 deferred until an independently demonstrated fault class justifies its extra fixture and maintenance burden.
5. Keep recursive JSON-domain validation and CLI NaN/Infinity rejection as a separate P1 hardening child and public-API acceptance prerequisite. Do not mix it into the metamorphic-test change set.

This is a **test-architecture proposal**, not a runtime component, wrapper, cache, snapshot, dependency, schema, or pipeline rewrite. It adds no product runtime hop or permission.

## 2. Why this is the minimum

The current comparator already exposes a pure function boundary suitable for relation tests. A new runtime abstraction would duplicate validation or serialization responsibilities and introduce unmeasured copying/maintenance cost. A test-only fixture layer centralizes valid preconditions without changing comparator semantics or weakening its contract. Direct assertions remain necessary because metamorphic relations can preserve systematic defects.

## 3. Acceptance plan — not executed

- For each relation, use at least one non-empty deterministic valid input and assert exact output partitions and counts.
- MR-2 must exchange before/after direction: added ↔ removed, changed snapshots swapped, unchanged preserved, output ordering deterministic.
- MR-4 must alter a valid semantic field while preserving event ID and prove the canonical serialized representation differs; assert exact changed snapshots.
- MR-1 must compare a non-empty replay to itself and assert empty changed/added/removed sets with all IDs unchanged.
- Retain existing outer-array permutation coverage; do not confuse it with semantic sequence-field mutation.
- Keep all test inputs inside the proposed strict JSON-safe domain. The separate P1 hardening task must later test rejected subclasses, custom objects, cycles, mixed/non-string keys, non-finite values, and CLI constants.
- Run tests only after an authorized exact-revision runner and test-only execution gate are established. Preserve RED/GREEN commits, raw output, environment, exit code, and exact fetchback.

## 4. Counterarguments, risks, and falsifiers

- Metamorphic relations may duplicate direct assertions or preserve common-mode defects.
- A shared fixture builder could hide invalid-input assumptions if it is not itself simple and independently reviewed.
- Extra test cases increase maintenance and execution time; no current measurement exists.
- Falsify or narrow this proposal if direct expected-output tests already cover the same fault classes, if a relation is unsound under the strict domain, if the fixture helper introduces coupling, or if later exact-revision tests show no incremental detection.
- Do not infer fault-detection improvement from the external paper OW2-SRC-080; its findings remain scoped to its studied systems.

## 5. Architecture-overhead review

- Pipeline remains synthetic fixture JSON → replay validation/normalization → OFFLINE_ONLY / LOCAL_SIMULATION envelopes → pure event-ID comparator → deterministic JSON diff.
- No runtime component, service, dependency, process, middleware, queue, provider, bridge, device, or copy/snapshot stage is proposed.
- Static complexity: test-only fixture construction and relation assertions scale with test input size; no runtime product cost is introduced by the proposal.
- Test-suite runtime, maintenance effort, CPU, memory, and fault-detection increment are NOT_MEASURED.
- Disposition: PROPOSED / NOT_IMPLEMENTED / NOT_TESTED / NOT_PROMOTED.

## 6. Blockers and safety

- Stage 4 runner feasibility remains BLOCKED: no authorized runner or matching workflow established.
- Tests, compile, CLI, CI, mutation probes, benchmark, and runtime remain NOT_RUN.
- OW2-BLK-006 remains active for rights, truth, real/private data, training, transfer, production, and live-use claims.
- Offline synthetic/documentary only. No real/private assets, game, provider, account, network, process, bridge, device, or actuation access.
- No source, test, schema, dependency, workflow, or acceptance-checkbox changes made.

## 7. Result and next action

**Stage 8 result:** MINIMAL_TEST_ARCHITECTURE_ADAPTATION_PROPOSED; NO_RUNTIME_ARCHITECTURE_CHANGE; NOT_IMPLEMENTED; NOT_TESTED; NOT_PROMOTED.

**Next:** Dedicated blocker-processing turn for the next eligible blocker in the module blocker register; do not combine it with promotion-candidate processing. Preserve the current runner and external-evidence gates.
