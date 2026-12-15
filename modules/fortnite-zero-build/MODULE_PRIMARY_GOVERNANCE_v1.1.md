# Fortnite Battle Royale — Zero Build Module Primary Governance

**Module ID:** MOD-FTN-ZB  
**Version:** 1.1  
**Status:** Active successor governance; supersedes v1.0; offline/synthetic development only  
**Source foundation:** STATE_CONSTITUTION.md v1.3 at 48acc705ae966407ab09507d8e63c1ae59e2e0f3  
**Source template:** docs/governance/MODULE_PRIMARY_GOVERNANCE_TEMPLATE.md v1.0
**Successor record:** This additive successor preserves v1.0 unchanged and implements user-authorized checklist-integrity rules. v1.0 remains retained as historical baseline.

## 1. Identity and authority

This document is the protected module baseline. Only the append-only execution checklist at the end may be autonomously updated. Any other amendment requires a user-approved successor version. Binding sources: project constitution, foundational agent instructions, shared bridge/command contracts, and the root state footer.

Pointers: AGENT_INSTRUCTIONS.md; WORK_CHECKLIST.md; TASK_HANDOFF.md; ../../docs/governance/OUTSTANDING_TASKS.md; ../../docs/governance/CLAIM_ADAPTATIONS_LEDGER.md; ../../docs/governance/PROMOTED_CLAIMS_LEDGER.md; ../../docs/governance/ARCHITECTURE_OVERHEAD_AUDIT_LEDGER.md.

## 2. Scope and completion boundary

**Goal:** build an isolated Fortnite Battle Royale Zero Build event-provider module that consumes only explicitly permitted observations, preserves provenance, normalizes known Zero Build events, and submits eligible event intents through the shared versioned bridge boundary.

**In scope:** Zero Build only; documented/provider-approved event sources; manual user-directed inputs; authorized offline recordings; synthetic event fixtures; source health and unknown states; compact event features; timestamp/order/deduplication handling; user-visible source status and controls; offline acceptance tests.

**Out of scope:** Fortnite standard-build mode and other modes; Overwatch-specific event assumptions; hidden opponent state or tactical advantage inference; game-process/memory access; code injection; traffic interception/manipulation; anti-cheat interaction; unauthorized capture; direct device transport; autonomous live-game/account tests; device actuation.

**Inputs:** approved provider events, explicit manual inputs, authorized offline media, and synthetic fixtures.  
**Outputs:** versioned normalized events with source identity, timestamps/uncertainty, evidence reference, confidence or unknown, and policy disposition.  
**Bridge:** shared Lovense bridge adapter only; this module never owns device transport or safety decisions.

**Zero Build semantics are independent.** Build availability, build materials, build-state events, and build-mode assumptions must not be imported from standard Battle Royale. Any event taxonomy or mode identification must be source-backed; unknown mode or ambiguous playlist means abstain.

**Completion:** module docs, source/policy dossier, event contract/mapping, deterministic fixtures, test plan/results, privacy and failure handling, and explicit deferred joint-verification register. Documentation alone does not establish live compatibility or policy permission.

## 3. Atomic read map

Every turn: current constitution first; atomic read map; this governance; AGENT_INSTRUCTIONS.md; selected queue item; exact checklist item; latest handoff; relevant source/policy/bridge contract; matching process-ledger entries; root YAML footer. Escalate to full-document reads for first initialization, version change, contradiction, safety issue, or explicit audit.

## 4. Evidence and claim rules

Evidence statuses: VERIFIED, USER_REPORTED, INFERRED, NOT_RUN, BLOCKED. Claim classes: DEFINITION, DERIVATION, OBSERVATION, SIMULATION, EMPIRICAL, EXTERNAL. Simulation is not empirical evidence. Literature results do not establish transfer to Fortnite, Overwolf, the bridge, or device behavior. Preserve source claims, adaptations, promotion candidates, counterevidence, rejected alternatives, and negative results separately. Promotion requires the complete shared gate.

## 5. Safety, privacy, and policy

Follow constitution Sections 2–4 and 12. Offline-first, siloed development only. Do not launch or attach to a live game, operate an account, inspect original installed game files, interfere with protected processes/services, or bypass platform restrictions. No live transition without joint presence and explicit approval for that specific test. Live-use policy status is UNKNOWN until an authoritative source establishes the exact source/output use; technical feasibility is not permission. Capture locally by default, minimize data, avoid identifiers, bound retention, and never log raw proprietary/provider payloads or credentials. Fail closed on missing/ambiguous mode, source health, target, authorization, timestamps, or policy disposition.

## 6. Architecture and interfaces

Keep Fortnite provider adapter, Zero Build semantic mapper, normalized domain model, and shared bridge adapter separate. Shared lifecycle/event-envelope mechanics may be reused only where semantics match. Every event carries stable ID, game/profile/mode identity, source class/version, observation time and uncertainty, event-time estimate, confidence or unknown, evidence reference, policy disposition, and schema version. Never fabricate fields. Preserve raw evidence separately from derived features, with redaction and bounded retention. Prefer compact local event features over continuous raw-media telemetry.

## 7. Testing and acceptance

Use deterministic synthetic fixtures and permitted offline recordings only. Cover mode ambiguity, missing/unknown fields, duplicate/out-of-order/stale events, timestamp drift, missing modalities, source unavailable, reconnect, malformed payloads, privacy redaction, bridge rejection, concurrent event bursts, overload, cancellation, and safe abstention. Predeclare baselines and metrics; retain raw outputs. Do not claim tests, performance, provider support, or live behavior unless executed and verified.

## 8. Blocker-to-POC rule

When a capability, permission, dependency, or execution environment is unavailable, record the exact blocker and boundary, then build the safest useful one-click offline POC where feasible. Package synthetic fixtures, a single documented entry point, and acceptance checks. Do not bypass permission boundaries or represent a mock as live operation. Refine with matched baselines; use tensor/deep-learning methods only when they measurably outperform simpler methods. Simulate concurrent inputs, timing variation, missing/conflicting signals, overload, and recovery. Keep measured overhead separate from static inference.


## 9. Additive checklist integrity and completion gate

The module checklist is an additive, durable work record. It is not a progress summary that a loop may simplify or rewrite.

### 9.1 Immutable-by-default list; additive expansion only
- Preserve every existing checklist item ID, wording, ordering, acceptance criteria, and historical execution record.
- New requirements, discoveries, defects, dependencies, and implementation details are recorded as new stable-ID subtasks under the relevant parent. Subtasks may themselves receive subtasks recursively.
- Never delete, replace, merge away, reorder, or weaken an existing item or subtask. Do not overwrite historical evidence or prior status records.
- An item's checkbox is the only mutable field on its existing checklist line. The only normal checkbox transition is unchecked to checked, and it is mandatory once that item's complete acceptance criteria are met and evidence is recorded.
- Do not check an item merely because a work session ended, a file was drafted, a partial artifact exists, a dependency was mocked, or a test was planned.
- If new work is discovered before completion, add child tasks and leave the parent unchecked. A parent may be checked only when every required descendant is complete and every acceptance criterion is evidenced.
- A previously completed item remains a historical completion record. If a later regression or newly discovered requirement invalidates the current outcome, preserve the original line and add a new corrective child task/audit record; do not erase history.

### 9.2 Status and evidence semantics
- IN_PROGRESS means work has started; it is not completion.
- BLOCKED, DEFERRED, NOT_RUN, UNKNOWN, NOT_VERIFIED, and partial results are not complete.
- DONE_LOCALLY or SYNTHETICALLY_CHECKED may satisfy a specifically local/synthetic acceptance criterion only. They do not satisfy live, policy, provider, bridge, or physical-device criteria.
- DEFERRED_TO_JOINT_VERIFICATION is complete only for a checklist item whose explicit acceptance criterion is to prepare and register that later joint-verification task. It does not complete the deferred verification task itself.
- Every checked item must point to an artifact/evidence record and exact repository readback where repository changes are involved.

### 9.3 Subtask creation
Create stable-ID child tasks when:
1. a parent acceptance criterion contains multiple independently verifiable outcomes;
2. a blocker reveals a safe independent POC or substitute task;
3. a source, policy, dependency, failure mode, or test gap is discovered;
4. recursive audit finds ambiguous or insufficiently granular work; or
5. a partial result needs a distinct remaining-work record.

Each child records parent ID, owner/run, dependency, bounded outcome, acceptance criteria, evidence location, status, and next dependency. Add children without changing the parent's original text. Do not create speculative children without a traceable requirement or observed gap.

### 9.4 Module completion gate
The module is NOT_COMPLETE while any required checklist item or descendant is unchecked, in progress, blocked, deferred, unverified, or missing required evidence. Module completion requires:
- every required parent and descendant checkbox checked;
- all dependencies satisfied or explicitly classified under the approved deferred-joint-verification boundary;
- every acceptance criterion supported by its required evidence class;
- no orphan, duplicate, silently dropped, or unresolved required checklist item;
- recursive audit passed and recorded;
- all mandatory module artifacts and handoffs fetched back;
- no unresolved safety or policy blocker represented as accepted.

A checked bootstrap/documentation item does not imply module completion. The module-level state is determined by the entire recursive checklist tree, not by the number of checked boxes.

## 10. Mandatory per-turn ordering and recursive audit

Every manual or scheduled turn follows this exact priority:

1. **Governance/adaptation step:** read the governing documents and the relevant process-adaptation ledger entry; apply or record the applicable adaptation before task execution.
2. **First eligible checklist item:** immediately after the governance/adaptation step, work the first unchecked eligible item in the module checklist's declared order. Do not jump to a later item for convenience. A dependency, safety, permission, or source blocker may prevent execution; record it precisely, add only justified child tasks, and then select the next independent eligible item.
3. Complete one bounded item or a bounded subtask; update evidence, artifacts, queue, and handoff. If the item is not fully complete, leave its checkbox unchecked and record progress in additive subtask/ledger records.
4. Complete required architecture-overhead review and any other task outputs.
5. **Second-to-last action — high-fidelity recursive checklist audit:** inspect the entire checklist tree from root to deepest descendant, including all new additions. Verify stable IDs and ordering; parent-child links; duplicates/orphans; dependencies; acceptance criteria; evidence and exact readbacks; blocked/deferred/unknown states; checkbox transitions; parent completion consistency; and module completion eligibility. Record the audit result, paths/IDs inspected, discrepancies, and newly required additive subtasks. The audit itself must be the second-to-last action of the turn; do not perform additional task work afterward.
6. **Final action — persistence:** update the root YAML footer with the completed turn, audit result, exact changed paths/commit, remaining work, and one next action; fetch it back and verify exact content. Do not perform any other action after this persistence/readback action.

The first eligible checklist item takes precedence after the governance/adaptation step, not after optional research or housekeeping. Required claim intake and architecture audit are recorded in the governance/adaptation and turn-output sequence without silently displacing the first eligible item.

## Execution Checklist — Mutable Region

Only append dated execution records and update checkbox states here.

- [x] G01 — First-time initialization and scope reviewed.
- [ ] G02 — Module source manifest and clone provenance recorded.
- [x] G03 — Module-specific instructions and brief verified.
- [ ] G04 — Foundation, README, changelog, compatibility, and handoff verified.
- [x] G05 — Three-tier feature/work checklist populated.
- [ ] G06 — Source register and per-source policy dispositions completed.
- [ ] G07 — Architecture overview/contracts and test plan completed.
- [ ] G08 — Threat model, privacy, and policy assessment completed.
- [ ] G09 — Process adaptations and claim-ledger pointers reconciled.
- [ ] G10 — Queue dependencies and task IDs registered.
- [ ] G11 — One-click offline POC and acceptance checks defined where blocked.
- [x] G12 — Architecture-overhead audit recorded.
- [x] G13 — Footer updated; exact readback completed.

### Append-only execution records

| Date | Run/cycle/turn | Item | Result/evidence | Readback | Next |
|---|---|---|---|---|---|
| 2026-12-10 | Run 1 / Cycle 1 | G03 | VERIFIED: module instructions and brief fetched back; primary governance, foundation, checklist, and handoff also read back | community-development fetch-back verified | Create remaining module docs |
| 2026-12-10 | Run 1 / Cycle 2 | G01 | VERIFIED: module scope, protected boundaries, Zero Build-only semantics, and completion boundary reviewed | Successor v1.1 created; readback pending | Complete first eligible module work item |
| 2026-12-10 | Run 1 / Cycle 2 | G05 | VERIFIED: three-tier checklist populated; first outcome decomposed into three evidence-linked child subtasks | WORK_CHECKLIST.md and FEATURE_INVENTORY.md | Continue in checklist order |
| 2026-12-10 | Run 1 / Cycle 2 | G12 | VERIFIED: per-turn static architecture-overhead audit recorded; runtime measures explicitly NOT_RUN | ARCH-AUDIT-2026-12-10-FTNZB-002 | Continue in checklist order |

| 2026-12-10 | Run 1 / Cycle 2 closeout replay | G13 | VERIFIED: Cycle 2 root footer was committed and fetched back; exact footer blob c940b2275bc2ea7252c7588330c452989147caf5 is recorded in the original closeout | community-development; original footer commit a97a6bbcb6eca4add06e87e1e2b6cd2c87e2e222 | Continue Cycle 3 in checklist order |


| 2026-12-13 | Run 1 / Global Cycle 84 / Turn 1 | Jumpstart test evidence (FTNZB-TEST-002) | Exact committed classifier/test blobs verified; 8/8 existing fixtures and 10/10 contract tests passed. Checklist advancement NOT_ACCEPTED because earlier eligible work remains unresolved; rights status UNKNOWN / review DEFERRED. | Test receipt and checklist/queue/handoff fetch-back verified; no governance rule or checkbox changed here. | FTNZB-ARCH-001 after blockers/deferred items are retained |

| 2026-12-14 | Run 2 / Global Cycle 89 / Turn 1 | FTNZB-ARCH-006.a | VERIFIED: offline bridge compatibility gap matrix v0.1.0; compatible separation and missing TASK-CORE-002 adapter interface documented. Parent ARCH-006 remains OPEN/BLOCKED; no adapter/live compatibility claim. | architecture/contracts/BRIDGE_ADAPTER_COMPATIBILITY_ASSESSMENT_v0.1.0.md; blob ff06eab6b534f976adfaf458f7004093331e2b94; exact fetch-back verified | FTNZB-FEAT-001 after dependency check |


| 2026-12-14 | Run 2 / Global Cycle 91 / Turn 1 | FTNZB-FEAT-002.a | VERIFIED: official-source mode/playlist/phase/map field inventory; exact mode authority, optional context, exclusions, and abstention rules recorded. Current BR map availability UNKNOWN; no implementation/live claim. | sources/FTNZB-FEAT-002-CONTEXT-FIELD-INVENTORY-2026-12-14.md; blob c0fbcf7f67abc7f3c596f7fa3cc397d83ca65e11; exact readback verified | Seek approval for minimal context contract; keep parent FEAT-002 open |


| 2026-12-14 | Run 2 / Global Cycle 92 / Turn 1 | FTNZB-FEAT-002.b | VERIFIED: strict-minimal mode/context design draft v0.1.0; user selected approach 1; complete document approval pending; no implementation or tests | architecture/contracts/MODE_PLAYLIST_CONTEXT_DESIGN_v0.1.0.md; source intake FTNZB-LIT-005 and SOURCE_REGISTER pointer; exact readback recorded | Obtain approval of full design before planning/implementation |
