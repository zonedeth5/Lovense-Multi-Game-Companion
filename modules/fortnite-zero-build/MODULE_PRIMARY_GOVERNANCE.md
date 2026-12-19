# Fortnite Battle Royale — Zero Build Module Primary Governance

**Module ID:** MOD-FTN-ZB  
**Version:** 1.0  
**Status:** Initialized; offline/synthetic development only  
**Source foundation:** STATE_CONSTITUTION.md v1.3 at 48acc705ae966407ab09507d8e63c1ae59e2e0f3  
**Source template:** docs/governance/MODULE_PRIMARY_GOVERNANCE_TEMPLATE.md v1.0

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

## Execution Checklist — Mutable Region

Only append dated execution records and update checkbox states here.

- [ ] G01 — First-time initialization and scope reviewed.
- [ ] G02 — Module source manifest and clone provenance recorded.
- [x] G03 — Module-specific instructions and brief verified.
- [ ] G04 — Foundation, README, changelog, compatibility, and handoff verified.
- [ ] G05 — Three-tier feature/work checklist populated.
- [ ] G06 — Source register and per-source policy dispositions completed.
- [ ] G07 — Architecture overview/contracts and test plan completed.
- [ ] G08 — Threat model, privacy, and policy assessment completed.
- [ ] G09 — Process adaptations and claim-ledger pointers reconciled.
- [ ] G10 — Queue dependencies and task IDs registered.
- [ ] G11 — One-click offline POC and acceptance checks defined where blocked.
- [ ] G12 — Architecture-overhead audit recorded.
- [ ] G13 — Footer updated; exact readback completed.

### Append-only execution records

| Date | Run/cycle/turn | Item | Result/evidence | Readback | Next |
|---|---|---|---|---|---|
| 2026-12-10 | Run 1 / Cycle 1 | G03 | VERIFIED: module instructions and brief fetched back; primary governance, foundation, checklist, and handoff also read back | community-development fetch-back verified | Create remaining module docs |
