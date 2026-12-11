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
