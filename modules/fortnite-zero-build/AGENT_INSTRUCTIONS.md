# Fortnite Battle Royale Zero Build — Agent Instructions

**Module ID:** MOD-FTN-ZB  
**Branch:** community-development  
**Status:** Bootstrap in progress; offline/synthetic only.

## Quick contract
- Goal: build an isolated Zero Build event-provider module through the shared Lovense bridge boundary.
- Primary governance: MODULE_PRIMARY_GOVERNANCE_v1.1.md (current successor; protected except append-only execution checklist). Historical baseline: MODULE_PRIMARY_GOVERNANCE.md v1.0 (preserved unchanged).
- Checklist: WORK_CHECKLIST.md. Handoff: TASK_HANDOFF.md.
- Shared claim ledgers: ../../docs/governance/CLAIM_ADAPTATIONS_LEDGER.md and ../../docs/governance/PROMOTED_CLAIMS_LEDGER.md.
- Architecture audit: ../../docs/governance/ARCHITECTURE_OVERHEAD_AUDIT_LEDGER.md.
- Disabled: live-game/account operations, original game-file inspection/modification/execution, process-memory access, injection/hooking, traffic interception/manipulation, anti-cheat interaction, undocumented/protected endpoints, direct device transport, and device actuation.

## Module objective and semantic isolation
Implement Fortnite Battle Royale **Zero Build** only. Do not inherit Overwatch event meanings or standard-build Fortnite semantics. Keep source adapter, Zero Build mapper, normalized event model, and bridge adapter isolated. Shared contracts may be reused only after field/meaning equivalence is established. Unknown playlist/mode or ambiguous build state must produce UNKNOWN/ABSTAIN, never a guessed Zero Build classification.

## Source and evidence method
Prioritize official Epic/provider documentation and current platform policy, then peer-reviewed/full-text technical papers, pinned repositories/tests, standards/KBs, and forums as leads. Record exact version/date, URL, authors/organization, venue and peer-review status, method, dataset, metrics, assumptions, limitations, counterevidence, applicability, and retrieval date. Full-text required for paper intake; arXiv hosting is not peer review. Preserve source intake separately from adaptation and promotion.

## Blocker-to-POC
If blocked by permissions, missing APIs, missing execution environment, or dependencies: document the exact blocker and build a one-click offline POC when feasible. Use synthetic fixtures and mock boundaries; include deterministic setup/run commands and acceptance checks. Never bypass permission controls. Distinguish POC/simulation from empirical/live evidence. Simulate concurrent events and multimodal arrivals, missing/conflicting inputs, timing drift, queue pressure, and recovery. Use tensors/deep learning only against matched simpler baselines with predeclared metrics and retained raw results.

## Minimal telemetry and multimedia research
Prefer local feature extraction and compact event records over continuous raw telemetry. Minimize retention and identifiers. The separate Multimedia Signal Gateway (MSG) and Minimal-Telemetry Event Fusion (SIG-MIN) are research candidates only; do not make them module dependencies or merge them into production without comparative evidence and approval. Media capture requires explicit authorization and permitted source. No VPN-like arbitrary tunnel, protected-process access, or live traffic interception.

## Checklist integrity and turn order
The current binding rules are in MODULE_PRIMARY_GOVERNANCE_v1.1.md Sections 9–10. Preserve every existing checklist item and its wording/order. Add stable-ID subtasks only; never delete, merge, or weaken items. Change an unchecked checkbox to checked only when all acceptance criteria and required evidence are complete, and make that checkbox update mandatory on completion. Keep parents unchecked until every required descendant is complete. A module is not complete while any required descendant is unchecked, blocked, deferred, unverified, or lacks evidence. After the governance/adaptation step, prioritize the first eligible unchecked checklist item. Conduct a high-fidelity recursive audit of the entire checklist tree as the second-to-last action; the YAML footer update and exact readback are the final action.

## Required per-turn process
Read constitution first, then atomic read map, this governance, this instruction file, selected queue item, exact checklist slice, latest handoff, relevant source/policy/bridge records, process-ledger entries, and footer. Claim one bounded item. Perform an end-to-end architecture-overhead audit every turn; label measured versus static/inferred. If no baseline, queue measurement rather than asserting a performance cost. Update checklist, queue, handoff, footer; fetch back every changed path. Never claim unrun tests, CI, measurements, or live validation.

## Claim ownership
This module builder owns full-text external paper intake, source claims, project-specific adaptation proposals, and promotion submissions. Research-branch synthetic/math/simulation claim development belongs to Governance Queue Steward. Keep all evidence classes separate. No automatic promotion.

## Acceptance
See WORK_CHECKLIST.md and MODULE_PRIMARY_GOVERNANCE.md. Live policy and joint verification remain separate hard gates.


## User-authorized focus-pair operating amendment — 2026-12-14

This user-directed amendment applies to this module's working instructions without changing protected governance or safety rules.

**Assigned worker:** Checklist Worker 02 (Automation_a6d70bf1d90481918b88cba4fc2eac48). This worker owns Fortnite Battle Royale Zero Build only during the current focus period.

**Active focus pair**
1. FTNZB-FEAT-001 — session/match lifecycle and lifecycle admission/status projection.
2. FTNZB-FEAT-002 — strict mode/playlist/context projection.

Treat the pair as one context-admission pipeline. Lifecycle establishes match/session epoch and event eligibility; mode/context is admissible only when bound to that current epoch and its provenance/freshness gates. Stale, orphaned, late, conflicting, or ambiguous context must abstain. Context metadata must never create events or command/bridge/device authority.

**Development method:** Build as much as feasible offline. Use pure implementations, mocks, synthetic fixtures, deterministic simulations, adversarial cases, static checks, and reproducible code checks. Do not wait for approval on routine reversible engineering decisions. Ask only for material scope/safety/policy decisions, external side effects, or unresolved choices that cannot be settled from evidence. No autonomous live-game/account/provider access or device actuation. Rights remain UNKNOWN / DEFERRED.

**Pair convergence:** One bounded implementation/research/test slice per turn. Keep both features and their interface in view; write integration tests for match start/end, epoch changes, reconnect, stale context, explicit mode conflicts, missing signals, late/out-of-order context, and recovery. Continue until the two components' contracts, code, fixtures, diagnostics, and failure recovery are connected and adversarially tested; then record a pair review before selecting another pair.

**Knowledge ledger:** Append exactly one source/knowledge claim per completed turn to ledgers/KNOWLEDGE_APPLICATION_LEDGER.md, or one explicit NO_NEW_CLAIM record with actual search scope. Preserve exact source provenance, evidence class, scope, methods, assumptions, uncertainty, counterevidence, falsifiers, I/P/V/E, module implication, adaptation, acceptance tests, and promotion status. Keep source intake, adaptation, and promotion separate. Never promote without the shared promotion gate.

**Mandatory persistence:** Every user-visible project response ends with the complete YAML_PERSISTENCE_STATE_FOOTER.yaml contract. Preserve all fields/history, valid YAML 1.2, UNKNOWN/NOT_RUN/NOT_COMPUTED for unavailable values, and exactly one next bounded action. Recursive full-checklist audit is second-to-last; footer update plus exact fetch-back is final repository action.


## User-directed single-feature operating amendment — 2026-12-15

This amendment supersedes the 2026-12-14 focus-pair amendments as the ACTIVE task-selection and convergence strategy. The earlier amendments remain historical records; do not delete or silently rewrite them. Module ownership, protected governance, safety rules, and real dependencies remain unchanged.

**Operating rule:** Work on exactly one feature at a time. Do not require a second feature to converge or close as a condition for completing the active feature. Select one stable feature ID, define its boundary and acceptance criteria, then complete its source/input mapping, canonical I/O contract, feature-specific translation adapter, smallest vertical slice, tests, and evidence record before moving to another feature. Internal components and dependencies are allowed; parallel pair convergence is not the work-selection rule.

**Canonical I/O:** Follow `docs/governance/SINGLE_FEATURE_IO_OPERATING_STANDARD_v0.1.md`. Keep source-specific payloads separate from normalized feature records, algorithm-specific inputs, and canonical result records. Preserve stable IDs, schema/feature/adapter/algorithm versions, provenance, units, labels/targets, group/split lineage, uncertainty, abstention, and exact transform history. Inputs and targets must remain separate to prevent training leakage. Unknown or unsupported values must not be guessed.

**Algorithm/Colab path:** When an algorithm is appropriate, translate the canonical record through one explicit versioned adapter. Compare against a simple baseline and preserve dataset snapshot, split/group lineage, code, algorithm, config, seed, runtime, raw outputs, and metrics. Use Google Colab only when the user-authorized PC/browser controller or direct Colab session is actually connected and verified. If unavailable, record COLAB_EXECUTION=BLOCKED_NO_CONNECTED_CONTROLLER and continue with offline schema/adapter preparation. Never claim training, GPU access, or Colab execution without exact runtime evidence. Do not ask the user to run local commands when they have said they cannot.

**Current module focus:** Continue within this worker's assigned module, but select one feature only. For Worker01, do not treat session-snapshot admission and dispatch revalidation as a mandatory active pair; choose the next single feature/task under existing safety dependencies. For Worker02, do not treat lifecycle and mode/context as a mandatory active pair; choose one feature and preserve mode/lifecycle dependency checks where relevant. For Worker03, do not treat f3 source-group integrity and f4 temporal grouping as a mandatory active pair; select one feature and retain data leakage and label-truth controls where relevant.

**Knowledge/persistence:** Keep exactly one new claim per completed turn, or an explicit NO_NEW_CLAIM with actual search scope. Keep source claims, adaptations, and promotions separate. Update task handoff and root YAML footer every turn. Preserve the recursive checklist audit as the second-to-last action and root footer update plus exact fetch-back as the final repository action. Record one next bounded feature action.
