# Atomic Read Map

Use this index to minimize repeated context ingestion while retaining complete governing semantics. Every pointer is a stable file + heading. Do not infer missing sections.

## Turn-open — mandatory compact compliance check

Read this section at the beginning of every turn:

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
