# Atomic Read Map

Use this index to minimize repeated context ingestion while retaining complete governing semantics. Every pointer is a stable file + heading. Do not infer missing sections.

## Turn-open — mandatory compact compliance check

Read this section at the beginning of every turn. The sign-in and shared-knowledge requirements below are hard gates, not optional documentation:

0. Append a SIGN_IN event to `docs/governance/LLM_AGENT_SIGN_IN_REGISTER.md` before substantive work. Then read the complete `docs/governance/SHARED_AGENT_KNOWLEDGE.md` and this Atomic Read Map. Record exact blob revisions in the sign-in register. If either file cannot be read, stop substantive work and record the blocker.
1. Fetch current `STATE_CONSTITUTION.md` and confirm branch/version.
2. Read only invariant sections `#2`, `#3`, `#4`, `#12`, and `#14` plus any section explicitly implicated by the task.
3. Read the current module's `MODULE_PRIMARY_GOVERNANCE.md` Sections 1–8, but on repeat turns use its atomic pointers to retrieve only the relevant headings after verifying version unchanged.
4. Read the current module's `AGENT_INSTRUCTIONS.md` quick contract and task-specific section.
5. Read the selected queue item, module checklist slice, latest handoff, and process-ledger index plus matching entries.
6. Emit this internal compliance receipt at turn opening (in handoff/report; not a substitute for required YAML footer):
   - Foundation version unchanged: PASS/FAIL
   - Module governance version unchanged: PASS/FAIL
   - Task ID and acceptance criteria resolved: PASS/FAIL
   - Current claim/dependency status checked: PASS/FAIL
   - Applicable safety/policy gates checked: PASS/FAIL
   - Applicable skill loaded: PASS/NOT_APPLICABLE/BLOCKED
   - One bounded next action identified: PASS/FAIL
7. If any required item fails, stop only the affected work and record the blocker. Do not continue under an assumed rule.

## Atomic source pointers

| Purpose | Pointer | Retrieval rule |
|---|---|---|
| Mission/core invariants | `STATE_CONSTITUTION.md#1-4` | Every turn; section-level |
| Game isolation and authorization | `STATE_CONSTITUTION.md#12` | Every turn when game-related; always for live boundary |
| Agent loop and research | `STATE_CONSTITUTION.md#13-14` | Every turn |
| Project-specific immutable rules | `docs/governance/FOUNDATIONAL_AGENT_INSTRUCTIONS.md#1-9` | Every turn; fetch version, then exact needed sections |
| Queue/claims | `docs/governance/OUTSTANDING_TASKS.md#queue-rules` | Every turn |
| Checklist | Module `WORK_CHECKLIST.md` exact item ID | Every turn |
| Process learning | `docs/governance/PROCESS_IMPROVEMENT_LEDGER.md#current-ledger-entries` | Index every turn; matching entry only |
| Module contract | Module `architecture/contracts/*` | When implementing against that contract |
| Source/API | Module `sources/SOURCE_REGISTER.md` and pinned source record | When current item depends on source |
| Test harness | Module `tests/TEST_PLAN.md` and relevant fixture manifest | When testing |
| YAML state | `YAML_PERSISTENCE_STATE_FOOTER.yaml` | Every turn; schema + current values |

## Read escalation

Read a full source document only when: first-time module initialization; source version changed; a relevant pointer is unresolved; a contradiction is detected; a safety/policy issue arises; or the user explicitly requests a full audit. Record escalation reason and sections read. Never trade correctness for token savings.


## Per-turn ownership and architecture audit pointers

Every turn must also consult:
- Claim ownership and evidence routing: `STATE_CONSTITUTION.md#17`.
- Research-branch synthetic/math/simulation claims: `research/signal-fusion-pixel-mapping/CLAIM_INTAKE_LEDGER_CYCLE55.md` and current research-branch `STATE.yaml`; fetch the current research branch, not production.
- Product-module full-text paper intake, adaptation, and promotion: module source/claim intake ledger, adaptations ledger, and promoted-claims ledger referenced by that module's governance/checklist. If any ledger is missing, create a queued additive bootstrap task; do not imply it already exists.
- Architecture-overhead audit: inspect the whole pipeline and append the turn's scoped findings to the architecture/process ledger or module handoff. Separate measured overhead from static inference and record a measurement task when no baseline exists.

Role split: Morning and Afternoon own complete full-text external paper intake plus module adaptations/promotion submissions; Governance Queue Steward owns synthetic/mathematical/simulation claim work on the research branch. All three perform the architecture-overhead audit every turn.

- Per-turn architecture audit history: `docs/governance/ARCHITECTURE_OVERHEAD_AUDIT_LEDGER.md`; append each turn's scoped result, separating measured from inferred findings.
- Shared adaptation ledger: `docs/governance/CLAIM_ADAPTATIONS_LEDGER.md`.
- Shared promoted claims ledger: `docs/governance/PROMOTED_CLAIMS_LEDGER.md`; do not add claims before the promotion gate passes.


## Nine-turn numbered stage protocol — user-authorized 2026-12-15

This protocol overlays the existing queue-driven, one-bounded-checklist-item workflow. It does not replace task priorities, module assignments, safety gates, evidence standards, or acceptance criteria. Execute exactly ONE numbered stage per run/turn; never combine or skip stages. Stage state is module-local and must be carried in that module's latest handoff and the root YAML footer. If state is missing or ambiguous, reconcile repository evidence before proceeding; do not guess the stage.

1. State extraction and governance initialization: fetch the constitution first; read atomic governance, queue, module instructions/governance/checklist, footer, latest handoff, relevant contracts and claims; verify dependencies and claim one eligible bounded objective. This setup stage does not itself authorize product implementation.
2. Orthogonal concept research: investigate one relevant concept from a distinct technical domain; define the analogy, structural mapping, limits, and falsifiers. Do not force analogies where they add no testable value.
3. Mathematical decomposition: formalize applicable variables, invariants, transforms, bounds, uncertainty, and complexity. If no meaningful mathematical claim applies, record NOT_APPLICABLE with rationale.
4. Technical verification: create or run deterministic offline/synthetic checks for the current claim or design; preserve raw results and exact revisions. No live-game/account/device testing.
5. Adversarial review: challenge assumptions with counterexamples, boundary cases, missing/conflicting inputs, failure propagation, and explicit falsification criteria.
6. Dialectic synthesis: compare competing explanations or approaches, resolve only what evidence supports, retain unresolved alternatives and rejected candidates.
7. Claim certification: record provenance, claim class, evidence state, uncertainty, limitations, counterevidence, and promotion status. Simulation and literature are not local empirical validation.
8. Architecture adaptation: propose or implement one smallest defensible additive adaptation within the selected module task; preserve bridge, consent, target, safety, privacy, queue, and policy invariants.
9. Persistence and recursive audit: verify every changed artifact by exact fetchback; reconcile queue/checklist/handoff; perform recursive checklist audit as the second-to-last action; update and fetch back the complete YAML footer as the final repository action.

Turn discipline:
- One numbered stage per turn, one bounded task slice per turn, and one knowledge claim or explicit NO_NEW_CLAIM per completed turn.
- The numbered stage is not permission to do unrelated work. If the stage does not fit the active task, record NOT_APPLICABLE and still complete only its bounded stage output.
- Every user-visible project turn and every scheduled run MUST end with the complete current root YAML_PERSISTENCE_STATE_FOOTER.yaml rendered as YAML. Never omit it for brevity. Never fabricate values; use UNKNOWN/NOT_RUN/BLOCKED as appropriate.
- The footer must include current stage number/title, stage sequence position, current task, and exactly one next bounded action. Update the repository footer and verify exact readback before claiming persistence.
- Setup/governance turns are recorded separately and do not silently advance the numbered stage counter unless the footer explicitly records the transition.

## Blocker and promotion-candidate processing overlay — additive 2026-12-15

This overlay preserves the nine top-level stages and their order. It adds two mandatory, separately scheduled work steps to the active task cycle; neither may be collapsed into ordinary status notes.

### A. Blocker-processing step
- Maintain the module blocker register at `modules/overwatch-2/ledgers/BLOCKER_REGISTER.md`.
- At the start of the assigned blocker turn, reconcile it against the root footer, module handoff, queue, and checklist.
- Process exactly one blocker per dedicated turn: establish its exact scope and dependency, identify owner and evidence required, investigate only that bounded issue, then record RESOLVED with evidence, DEFERRED_WITH_REASON, or REJECTED_AS_NOT_A_BLOCKER with rationale.
- Never mark a blocker resolved from an unsupported narrative, a missing result, or progress on an unrelated task.
- Independent safe work may continue around a pending blocker; do not bypass user-decision or safety gates.

### B. Promotion-candidate processing step
- Maintain the module candidate register at `modules/overwatch-2/ledgers/PROMOTION_CANDIDATE_REGISTER.md`.
- Process exactly one candidate per dedicated turn against `docs/governance/PROMOTED_CLAIMS_LEDGER.md` and its full promotion gate.
- Inspect lineage, exact claim/scope, evidence class, methods, assumptions, limitations, counterevidence, alternatives, falsifiers, acceptance criteria, reproducibility, safety/policy, and transfer boundaries.
- Record READY_FOR_PROMOTION_REVIEW, DEFERRED_WITH_GAPS, REJECTED_WITH_REASON, or NOT_A_PROMOTION_CANDIDATE. Only write to the promoted ledger after every applicable gate passes; never equate qualification or registration with promotion.

### Turn scheduling
- Keep the existing nine-stage sequence unchanged.
- Add a dedicated blocker-processing substep and a dedicated promotion-candidate-processing substep as separate turns within the current task's Stage 8 work allocation, before Stage 9 persistence/recursive audit.
- Process one blocker or one promotion candidate per turn, never both in the same bounded work step.
- Current allocation: Turn 22 = blocker register initialization and triage; next blocker turn = OW2-BLK-003 prerequisite traceability. Next promotion turn = OW2-PROMO-CAND-001 (OW2-KNOW-013), after the assigned blocker-processing turn.
- Root YAML footer must expose active blocker IDs, candidate IDs, current processing lane, and the next exact item.
- Recursive checklist audit remains second-to-last repository action; root YAML footer update and exact fetchback remain the final repository action.


## Mandatory issue-scoped blocker preflight — additive 2026-12-15

Before any issue/task work begins, resolve its atomic pointer in `modules/overwatch-2/ledgers/ISSUE_BLOCKER_POINTERS.md` and record a compact blocker-preflight receipt. This is direction- and origin-independent: user request, queue, checklist, scheduled/parallel worker, handoff, discovered bug, research, planning, implementation, or testing all trigger the same gate.

- Resolve the stable issue ID to its exact pointer; if unmapped, use the registry fallback scan. A missing pointer never means no blockers.
- Review linked blocker rows and referenced evidence against the latest branch head; record each status, relevance, evidence freshness, and PROCEED / PROCEED_WITH_LIMITS / HOLD decision before substantive work.
- Re-run after scope changes, handoffs, owner/worker changes, and before moving from planning/research into implementation/testing.
- A quick review does not close blockers or grant approvals. Preserve independent safe work only when its preflight receipt explicitly documents why the blocker does not constrain that bounded action.
- Add a stable pointer for recurring/new issue IDs before substantive work; never silently repurpose an existing pointer.
- This preflight supplements, and does not replace, the existing turn-open compliance check, one-bounded-item discipline, blocker-processing turns, promotion gates, or Stage 9 recursive audit.



## Mandatory cross-loop sign-in and shared knowledge — user-directed 2026-12-16

Every LLM, scheduled worker, automation, and manual continuation MUST:

1. Sign in before substantive work by appending to `docs/governance/LLM_AGENT_SIGN_IN_REGISTER.md`. Use a unique entry ID and stable worker alias; record run/cycle/turn, task/pointer, branch and known starting revision, timestamp, and OPEN status. Do not use personal names, emails, secrets, or account identifiers.
2. Read the complete `docs/governance/SHARED_AGENT_KNOWLEDGE.md` on every turn. Record the exact blob SHA in the sign-in entry or a linked handoff. This is the canonical group-memory document for durable cross-loop knowledge and user-directed decisions.
3. Read the current Atomic Read Map and follow all other turn-open requirements. The sign-in and shared-knowledge reads do not replace constitution, module-governance, queue, checklist, blocker, safety, or skill reads.
4. Sign out by appending a separate SIGN_OUT event referencing the sign-in ID. Record outcome, changed artifacts/commit, tests actually run, blockers, one next action, and COMPLETE/BLOCKED/HANDOFF status. Never edit or delete earlier sign-in/out rows.
5. Treat an OPEN entry as active until its owner signs out or a later worker records a reasoned STALE determination after reconciling queue and handoff. A sign-in is coordination metadata, not test evidence or permission.
6. Add durable group knowledge to `SHARED_AGENT_KNOWLEDGE.md` only when it materially helps other loops. Each entry must carry provenance, evidence class, status, limitations, and a falsifier/review trigger. Append corrections as superseding entries; preserve history.

**Failure behavior:** If sign-in cannot be recorded, the shared knowledge document cannot be read, or the register conflicts with the queue, stop the affected substantive task and record the blocker. Do not silently bypass the protocol.

**Scope:** This is an additive coordination protocol. It does not change product priorities, protected foundations, safety gates, permissions, evidence standards, or the nine-stage task sequence.


## MOD-OW2 per-turn governance and claim-intake override — user-authorized 2026-12-18

This additive rule applies only to Overwatch module project turns and supplements the nine-stage protocol.

1. **Full governance read:** At the beginning of every MOD-OW2 project turn, read the complete current `modules/overwatch-2/MODULE_PRIMARY_GOVERNANCE_v1.2.md` (or its later successor), verify its exact blob SHA/version, and record it in the sign-in/read receipt. Do not use a cached excerpt as the turn-open governance read.
2. **Process memory:** Read the complete `docs/governance/SHARED_AGENT_KNOWLEDGE.md` every turn. Append durable process decisions/facts/corrections after work when warranted; otherwise record `NO_NEW_MEMORY_CHANGE`.
3. **Two claims:** Target two new high-signal, source-backed claims per MOD-OW2 turn, maximum two. Each must pass the provenance/method/scope/assumption/limitation/uncertainty/counterevidence/falsifier/evidence-class/verification requirements. Route claims to the correct source, adaptation, or research ledger.
4. **Shortfall:** Never fabricate claims or weaken source quality to fill a quota. If fewer than two qualify, record the actual search scope and `NO_NEW_CLAIM` for each unfilled slot, with reason.
5. **Precedence:** For MOD-OW2 only, this rule supersedes the earlier “one knowledge claim or explicit NO_NEW_CLAIM per completed turn” sentence in the nine-turn protocol. It does not change one-stage/one-bounded-task discipline or claim ownership.
6. **Footer:** Every user-visible MOD-OW2 project response ends with the complete valid YAML persistence footer. After repository work, update the canonical root footer additively and fetch back the exact contents before claiming persistence.
7. **No counter inference:** Read the root footer at turn opening and preserve its latest confirmed run/cycle/turn counters; never infer a new counter from chat-turn numbering.

This is a user-authorized process overlay, not a product feature, safety permission, media-rights grant, or canonical video-pipeline change.
