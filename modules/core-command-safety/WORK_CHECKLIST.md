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
- [ ] CORE-POL-001 — Validate target exists in current discovery snapshot and is not wildcard/all-toy.
- [ ] CORE-POL-002 — Validate consent, command kind, intensity, finite duration, and parameter bounds.
- [ ] CORE-POL-003 — Enforce cooldown, duplicate suppression, bounded queue, and deterministic priority.
- [ ] CORE-POL-004 — Define uncertain delivery latch, block ordinary actuation, and manual recovery.
- [ ] CORE-POL-005 — Define disconnect, timeout, malformed response, and reconnect behavior.

### C. Adapter and application boundary
- [ ] CORE-ADP-001 — Define transport-independent adapter interface and mock implementation.
- [ ] CORE-ADP-002 — Map approved intents to the one Lovense phone LAN bridge.
- [ ] CORE-ADP-003 — Ensure no module/UI path bypasses policy validation.
- [ ] CORE-ADP-004 — Preserve TLS chain and hostname validation; reject HTTP fallback.

### D. Offline tests and evaluation
- [ ] CORE-TST-001 — Test missing, blank, unknown, stale, wildcard, and valid target IDs.
- [ ] CORE-TST-002 — Test missing authorization and authorization/target mismatch.
- [ ] CORE-TST-003 — Test Stop sentinel accepted only for Stop; indefinite activation rejected.
- [ ] CORE-TST-004 — Test priority, queue capacity, duplicate suppression, and cooldown.
- [ ] CORE-TST-005 — Test timeout, disconnect, malformed response, and uncertain-state latch.
- [ ] CORE-TST-006 — Retain exact commands, environment, raw output, and regression fixtures.

### E. Packaging, docs, and handoff
- [ ] CORE-DOC-001 — Document contract, integration boundary, failure states, and examples.
- [ ] CORE-DOC-002 — Document setup/configuration and safe diagnostics when implementation exists.
- [ ] CORE-DOC-003 — Maintain compatibility/versioning and module consumer guidance.
- [ ] CORE-DOC-004 — Update changelog, README, handoff, and known-gap register.

## Tier 3 — Bootstrap and execution records

- [x] CORE-BOOT-001 — Create objective workspace, governance copy, instructions, brief, foundation, checklist, source register, architecture contract, threat/policy records, test plan, and process map. Evidence: files committed and readback verified in Run 1 / Cycle 37.
- [x] CORE-CON-004 — Define typed Stop intent and explicit-target policy contract (shared queue TASK-CORE-001-A; completed Run 1 / Cycle 38).
- [ ] CORE-POL-001 — Implement target validator and deterministic offline tests (shared queue TASK-CORE-001-B; dependent on contract and code implementation authorization).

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
