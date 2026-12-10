# Overwatch 2 Module Work Checklist

Status vocabulary: NOT_STARTED, READY, IN_PROGRESS, BLOCKED, DONE_LOCALLY, SYNTHETICALLY_CHECKED, DEFERRED_TO_JOINT_VERIFICATION, ACCEPTED, REJECTED.

Evidence labels: VERIFIED, USER_REPORTED, INFERRED, NOT_RUN, BLOCKED. Claim classes: DEFINITION, DERIVATION, OBSERVATION, SIMULATION, EMPIRICAL, EXTERNAL.

## Tier 1 — Module outcome
- [ ] OW2-OUT-001 Define supported user workflows and full feature inventory.
- [ ] OW2-OUT-002 Confirm exact Overwatch 2 game identity/provider compatibility and source gates.
- [ ] OW2-OUT-003 Define acceptance criteria and live-verification deferrals.

## Tier 2 — Workstreams
### A. Source and policy
- [ ] OW2-SRC-001 Inventory official Overwolf GEP documentation and exact supported-game identity.
- [ ] OW2-SRC-002 Query current GEP event-status data for each required feature; preserve response and timestamp.
- [ ] OW2-SRC-003 Review current Blizzard EULA, Overwatch-specific third-party software guidance, and precise proposed outputs.
- [ ] OW2-SRC-004 Investigate official/manual user-directed fallback and offline recording permissions.
- [ ] OW2-SRC-005 Record licensing, version, privacy, and data-retention constraints.

### B. Architecture and contracts
- [ ] OW2-ARCH-001 Define provider lifecycle and health states.
- [ ] OW2-ARCH-002 Define raw observation schema and provenance.
- [ ] OW2-ARCH-003 Define normalized event envelope and schema version.
- [ ] OW2-ARCH-004 Define Overwatch event mapping, unknown handling, and source attribution.
- [ ] OW2-ARCH-005 Define ordering, deduplication, timestamp uncertainty, and bounded buffering.
- [ ] OW2-ARCH-006 Define shared bridge adapter boundary and capability mapping.

### C. Features and user experience
- [ ] OW2-FEAT-001 Match/session lifecycle.
- [ ] OW2-FEAT-002 Map/mode/queue metadata.
- [ ] OW2-FEAT-003 Kill/assist/death candidates, policy-gated.
- [ ] OW2-FEAT-004 Roster handling and identifier minimization.
- [ ] OW2-UI-001 Source status and degraded/unavailable states.
- [ ] OW2-UI-002 User mapping controls, enable/disable, consent and emergency stop.

### D. Safety, privacy, reliability
- [ ] OW2-SAFE-001 Threat model and fail-closed rules.
- [ ] OW2-SAFE-002 Data minimization, redaction, retention and logging rules.
- [ ] OW2-REL-001 Startup, late subscription, reconnect, shutdown, timeout and retry behavior.
- [ ] OW2-REL-002 Error classification, source health and degraded-mode behavior.

### E. Offline tests
- [ ] OW2-TEST-001 Synthetic GEP event/info fixtures.
- [ ] OW2-TEST-002 Schema validation and unknown-field compatibility tests.
- [ ] OW2-TEST-003 Duplicate/out-of-order/stale/missing event tests.
- [ ] OW2-TEST-004 Provider unavailable, partial features, late startup and reconnect tests.
- [ ] OW2-TEST-005 Privacy/redaction and no-raw-log tests.
- [ ] OW2-TEST-006 Bridge rejection/authorization contract tests.
- [ ] OW2-TEST-007 Performance baseline plan (latency, memory, CPU) with no invented measurements.

### F. Packaging and maintenance
- [ ] OW2-PKG-001 Configuration, installation, versioning and rollback plan.
- [ ] OW2-DOC-001 User guide, troubleshooting and compatibility documentation.
- [ ] OW2-HANDOFF-001 Final bootstrap handoff and later joint-verification register.

## Tier 3 — First-run governance/bootstrap
- [x] OW2-BOOT-001 Primary governance clone customized and source provenance recorded.
- [x] OW2-BOOT-002 Custom agent instructions created.
- [x] OW2-BOOT-003 Module brief and protected foundation created.
- [x] OW2-BOOT-004 Source register and policy dossier created.
- [x] OW2-BOOT-005 Architecture overview and event contract outline created.
- [x] OW2-BOOT-006 Threat model and synthetic test plan created.
- [x] OW2-BOOT-007 Process-adoption map and shared queue child tasks created.
- [ ] OW2-BOOT-008 Handoff/footer updated; exact readback complete.

## Per-item record
| Item ID | Status | Evidence | Claim class | Output / limitation | Next |
|---|---|---|---|---|---|
| OW2-BOOT-001..007 | DONE_LOCALLY | VERIFIED | DEFINITION / EXTERNAL | Governance, instructions, brief, foundation, source register, architecture draft, threat model, policy assessment, test plan, process map, and queue children created; GEP status query, synthetic fixture execution, footer/readback remain open | Complete final readback and footer |
