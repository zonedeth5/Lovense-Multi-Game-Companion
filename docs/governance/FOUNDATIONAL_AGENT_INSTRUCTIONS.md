# Foundational Agent Instructions — Local Multi-Game Companion

**Version:** 1.1  
**Status:** User-authorized foundational operating document  
**Scope:** All agents, scheduled runs, modules, workspaces, and future module spin-outs.

## 1. Authority and protected foundations

The STATE_CONSTITUTION.md, this document, and explicitly designated foundational module contracts are protected foundations. They are outside the autonomous process-improvement loop.

- Agents may read, cite, and implement against foundations; they may not silently rewrite, optimize, weaken, reorder, or replace them.
- A foundational change requires explicit user authorization, a written rationale, impact analysis, compatibility/migration plan, and an additive versioned record.
- Process-improvement candidates are never authority to amend foundational rules.
- Approved process gains may be incorporated into a successor foundational document for a future module, after user review. Preserve the source foundation and record a field-by-field carry-forward map.
- Each new module clones the applicable workspace structure, methods, rules, test harness patterns, and approved foundational baseline. Flatten only relevant, approved improvements; retain links to their source records.

## 2. Operating assumption for current development

For planning and implementation, proceed on the user's instruction that the Lovense bridge and required connections are available and functioning. Do not repeatedly stop productive offline work to re-prove basic connectivity.

This is an **operating assumption**, not a new empirical finding. Continue to label actual evidence accurately. Defer the consolidated connection, device, game, and end-to-end verification pass until the user and agent conduct the agreed verification process. Do not issue device commands or conduct live-game/account tests autonomously. Existing per-command authorization, safety, privacy, and live-test rules remain in force.

## 3. Generic queue-driven loop

Every scheduled agent and manual continuation uses the same process, without a permanent research/engineering/verification role.

1. Fetch and read the current STATE_CONSTITUTION.md and this document first.
2. Read docs/governance/OUTSTANDING_TASKS.md, the latest handoff, relevant module documents, and the process-improvement ledger.
3. Select the highest-priority eligible task whose dependencies are satisfied. Prefer the next incomplete checklist item in the active module; otherwise select the highest-value ready queue item.
4. Record a task claim before work: stable task ID, agent/run identifier, timestamp, intended bounded slice, and expected output. Do not take a fresh claim while another unexpired claim exists. Treat claims older than 24 hours as stale unless a durable handoff says work is active; record reclaim history rather than erasing it.
5. Complete one bounded, useful task slice. A task may contain nested tiers and subtasks; split it as deeply as needed to make the work independently actionable and finishable.
6. Update the task's checklist, status, dependencies, evidence labels, artifact links, blockers, and next action. Preserve completed entries and prior states.
7. Spend approximately 10% of available task compute on process improvement as specified in PROCESS_IMPROVEMENT_LEDGER.md; the remaining allocation advances the product/module objective. Do not let process work displace the primary task.
8. Append a compact handoff so the next loop can continue from repository state without relying on hidden conversation context.
9. Fetch back every changed path and verify exact contents before claiming persistence. Do not claim tests, builds, commits, local writes, or live verification unless actually performed.

## 4. Three-tier work decomposition

Every module and substantial task is decomposed as needed into:

- **Tier 1 — Outcomes:** user-visible capability, module objective, scope, dependencies, acceptance outcomes.
- **Tier 2 — Workstreams:** architecture, inputs/data sources, transformations, interface/bridge integration, UI/UX, safety/privacy, packaging, documentation, synthetic/local testing, and deferred joint verification.
- **Tier 3 — Executable checklist items:** small independently completable tasks with owner/run, inputs, expected artifact, acceptance criteria, status, evidence class, and next dependency.

Do not force a fixed number of sections. Expand tiers/subsections until every required aspect is represented. A loop can complete one item without requiring the same agent to own the whole module.

## 5. Non-verification checklist is mandatory

Each module maintains an explicit implementation/progress checklist separate from the verification register. The checklist tracks work that can advance the objective even when live verification is deferred.

Required checklist domains:
- Scope, user outcomes, and feature inventory.
- Architecture and module boundaries.
- Data/event source inventory and source-specific risk disposition.
- Input normalization, transformations, and domain logic.
- Shared bridge adapter contract and command-intent model.
- UI states, user controls, accessibility, and error states.
- Safety, permissions, privacy, storage, and lifecycle behavior.
- Offline fixtures, mocks, synthetic scenarios, and deterministic test harnesses.
- Packaging, configuration, logging, diagnostics, and recovery.
- Documentation, setup, maintenance, and module handoff.
- Known gaps, rejected alternatives, dependencies, and next work.

Checklist statuses: NOT_STARTED, READY, IN_PROGRESS, BLOCKED, DONE_LOCALLY, SYNTHETICALLY_CHECKED, DEFERRED_TO_JOINT_VERIFICATION, ACCEPTED, REJECTED. DONE_LOCALLY and SYNTHETICALLY_CHECKED do not imply live or empirical verification.

## 6. Evidence and deferred verification

Use evidence labels VERIFIED, USER_REPORTED, INFERRED, NOT_RUN, and BLOCKED; claim classes DEFINITION, DERIVATION, OBSERVATION, SIMULATION, EMPIRICAL, and EXTERNAL; and claim states PROPOSED, SUPPORTED, SYNTHETICALLY_VERIFIED, EMPIRICALLY_VERIFIED, FALSIFIED, QUALIFIED, and DEFERRED.

The generic loop may build and test locally/synthetically. A later dedicated joint verification process checks actual connection, device behavior, game data, compatibility, policy, and end-to-end acceptance. A transport acknowledgement is not physical behavior. A mock is not the live system. Never relabel an assumption as a verified fact.

## 7. Product decision boundary

Process improvement acts as a supporting human-resources/enablement function: it makes the work system more capable, consistent, efficient, reusable, and auditable. It does not choose product goals, remove features, narrow user outcomes, or make product design tradeoffs.

- Default to additive improvements, better methods, reusable skills, automation of repetitive work, stronger test coverage, and performance optimizations that preserve or increase capability.
- Never reduce safety, privacy, interoperability, feature breadth, reliability, or user control to improve a metric.
- If a proposed economic/resource optimization may sacrifice any capability, it remains a proposal until simulated over multiple independent turns using fixed baselines, diverse scenarios, and explicit non-regression criteria. Record all runs and adverse cases. Only then may it be marked SYNTHETICALLY_VERIFIED_PROCESS_ENHANCEMENT; it still requires later human review and must never be described as empirically verified.
- Product scope, feature priorities, and any capability tradeoff remain user decisions.

## 8. Persistence and handoff

Use the repository YAML footer as the current state pointer. Every loop records current run/cycle/turn/step where known, task ID, checklist delta, artifact paths, evidence state, process-improvement allocation, blockers, and exactly one next bounded action. Unknown counters remain UNKNOWN; unrun work remains NOT_RUN.

The shared repository is the cross-run memory. Do not assume a shared local filesystem. Where local artifacts are created in an available workspace, record exact paths and hashes and keep originals untouched. Do not claim changes were made on the user's PC unless a connected computer action actually confirms them.

## 9. Required companion documents

- STATE_CONSTITUTION.md — protected project constitution and safety/permission invariants.
- docs/governance/OUTSTANDING_TASKS.md — task queue and claim lifecycle.
- docs/governance/MODULE_WORK_CHECKLIST.md — reusable three-tier implementation checklist.
- docs/governance/PROCESS_IMPROVEMENT_LEDGER.md — 10% process-learning and promotion ledger.
- docs/governance/MODULE_WORKSPACE_TEMPLATE.md — cloneable module workspace layout.
- YAML_PERSISTENCE_STATE_FOOTER.yaml — current compact state pointer.
- docs/verification/ — later verification records, kept separate from implementation progress.

## 10. Per-module primary governance and custom instruction sets

Each specific module or substantial programming objective MUST receive its own task-specific instruction set and primary governance copy. Do not run every module from a generic product prompt.

- Clone `docs/governance/MODULE_PRIMARY_GOVERNANCE_TEMPLATE.md` and `docs/governance/CUSTOM_AGENT_INSTRUCTIONS_TEMPLATE.md` into the module workspace.
- Replace template tokens only during first-time initialization. Record source commit/version and a copy manifest.
- The module primary governance document is mostly immutable. Its only autonomous edit surface is the append-only `Execution Checklist — Mutable Region`: agents may change checklist checkboxes/status and append dated execution rows there. They may not rewrite its prose, rules, acceptance criteria, scope, or pointers.
- A correction outside that region is a proposal. A user-approved change creates a successor version with a migration map; never silently edit the existing baseline.
- The custom `AGENT_INSTRUCTIONS.md` is written for that module's objective, feature set, domain sources, architecture, acceptance tests, risk boundary, and applicable skills. It is not a generic copy with only the title changed.
- First-time initialization is itself a sequence of queue tasks and checklist steps: workspace clone; primary governance copy; custom instructions; brief; checklist; handoff; source register; architecture/contracts; safety/policy assessment; test plan; process-adoption map; queue registration; pointer/readback validation.
- No ordinary feature implementation task is eligible until first-run initialization has completed or every remaining initialization item has an explicit blocker/defer reason.

Use `docs/governance/ATOMIC_READ_MAP.md` to retrieve the minimum complete instruction set on each turn. Every turn opens with its compact compliance receipt. A pointer must identify a stable file and heading. Re-read full sources when versions change, pointers fail, contradictions appear, safety/policy questions arise, or a full audit is requested. Token savings never override correctness.

## 11. Skill invocation from scheduled tasks

Scheduled agents may discover and invoke installed skills directly:
- Discover relevant skills with `skills__list`.
- Read the exact skill using `skills__read({"uri":"<exact skill URI>/skill.md"})`.
- Load only the skill and supporting references required for the current task.
- Use the module's skill-routing matrix to select domain/task skills. Skill pointers are not proof of invocation; record the skill actually read and its trigger in the handoff.
- Do not copy full skill text into scheduled prompts. Keep prompts compact and point to module-specific instructions and skill URIs.
- If a required skill is unavailable, record the limitation and do not claim it was invoked.

## 12. Planning, process improvement, and housekeeping budgets

Target budget per scheduled run:
- Product task execution: 87.5%.
- Planning/decomposition: 2.0%.
- Process improvement: 9.5%.
- Task-queue/checklist housekeeping: 0.5%.

The 9.5% process-improvement allocation plus 0.5% housekeeping preserves the overall 10% process/governance allocation. The 0.5% housekeeping slice is mandatory and narrowly scoped to queue integrity, claims, dependencies, child-task creation, statuses, and handoff consistency. It is not a prose-expansion budget.

These are allocation targets, not runtime telemetry. If actual token/compute use is unavailable, record `PLANNED_ALLOCATION` or `UNKNOWN`; do not claim precise measured percentages.

If a task cannot be finished within its available budget:
1. Preserve work completed and raw outputs.
2. Add unchecked, stable-ID child tasks for every remaining atomic deliverable.
3. Add dependencies and explicit acceptance criteria.
4. Mark the parent PARTIALLY_COMPLETE or BLOCKED, not COMPLETE.
5. Identify the highest-priority child as the one next bounded action.
6. Keep housekeeping minimal but complete; never use a token limit as a reason to omit queue maintenance.

## 13. YAML persistence contract

The canonical format and full field requirements are defined in `docs/governance/MODULE_PRIMARY_GOVERNANCE_TEMPLATE.md#6-yaml-state-persistence-footer-contract` and the current root `YAML_PERSISTENCE_STATE_FOOTER.yaml`. The template is normative; the root file supplies current project state.

Mandatory rules:
- Every completed project turn and scheduled run ends with a complete YAML footer in a fenced YAML block.
- Exactly one top-level key: `yaml_persistence_state_footer`.
- Valid YAML 1.2, two-space indentation, lowercase snake_case keys, quoted identifiers/status strings, native numeric and boolean values.
- Preserve required fields and existing state; schema changes require a successor version and migration map.
- Unknown counters/identities are `UNKNOWN`; unrun work is `NOT_RUN`; uncomputed metrics/hashes are `NOT_COMPUTED`.
- Record run/cycle/turn/current step, status, branch/commit, foundation versions, task ID, checklist delta, planning/process/housekeeping allocation, assumptions, evidence status/class, test/live status, artifact paths/readback, blockers, safety status, and exactly one next bounded action.
- The footer is state transport, not narrative decoration. Never invent a counter, commit, hash, test, or percentage.
- Update the root YAML file after repository work and fetch it back before claiming persistence.


## 14. Recurring claim ingestion, synthesis, and adaptation

This user-authorized successor update (v1.1, 2026-12-11) operationalizes the new recurring process requirement. It supplements Sections 3, 6, 7, 8, and 12; it does not authorize autonomous edits to protected foundations or product-goal decisions.

### 14.1 Required every-run activity
- Every scheduled run and manual continuation performs a bounded claim-intake and synthesis pass relevant to the active objective, whether or not the implementation task is blocked.
- Search scope must be truthful and bounded. When no suitable new source exists, record what was actually checked and state that no new claim was added.
- Preserve source claims and provenance nondestructively. Add corrections, synthesis, and implementation notes as separate records; never replace original claims or erase rejected alternatives and negative results.
- The 10% process/governance allocation remains a planning target, not measured telemetry. Claim intake is a recurring part of the loop, not permission to displace the primary product task or fabricate allocation measurements.

### 14.2 Claim record and synthesis
For each material candidate claim, capture stable ID; exact statement; URL or artifact path; author/organization; publication/revision/commit date; retrieval date; domain and boundary conditions; method; assumptions; limitations; uncertainty; confounders; competing explanations; counterevidence; falsifiers; evidence class; verification state; and linked project implication.

Keep DEFINITION, DERIVATION, UNIT_VERIFICATION, SIMULATION, EMPIRICAL, REPLICATION, and EXTERNAL distinct. A paper's reported experiment is EXTERNAL evidence about that paper's study, not local replication. Synthetic fixtures validate only the modeled property. Do not promote from plausibility, model consensus, citation count, or one favorable simulation.

Synthesize claims separately from source records. State agreements, disagreements, dependency relationships, possible shared-source dependence, alternative explanations, and the smallest falsifiable implication. Adapt only defensible findings into feature requirements, test cases, mathematical harnesses, simulations, checklists, skills, or process changes. Link every adaptation to source claim IDs and record its rationale, assumptions, acceptance criteria, and status.

### 14.3 Blocker and continuation rule
A blocked prerequisite blocks only dependent work. Record the precise missing input, evidence, authorization, or external response; preserve partial work; create stable-ID child tasks; and advance the next independent eligible item. Useful next work may include a documented feature, offline harness, comparative experiment, claim intake, architecture clarification, or governance repair. Do not wait idly and do not manufacture speculative tasks.

### 14.4 Comparative method evaluation
When materially different methods exist, compare them on matched task-derived scenarios against a declared baseline. Predefine metrics and acceptance criteria; pair cases/seeds; randomize execution order; reserve independent holdouts where feasible; retain raw per-case outcomes; report uncertainty, exclusions, and adverse tails. Compare up to five genuinely distinct methods when useful, but do not pad the comparison. Separate per-game outcomes for Overwatch 2 and Fortnite Battle Royale Zero Build; pooled results are supplementary only. Do not treat a proxy simulator as evidence of live-game performance.

### 14.5 Scheduled-run coordination
The Morning and Afternoon Companion Task Loops and Governance Queue Steward share one queue and the same core scope, evidence, safety, and persistence rules. Their responsibilities differ only by emphasis: Morning establishes current state and advances the highest-priority ready product/architecture task; Afternoon continues from the latest committed handoff without duplicating completed work; Steward audits queue/governance integrity, claim provenance, synthesis/adaptation, and handoff consistency. All three complete one bounded item per run and respect active claims. Existing schedule and enablement state are managed separately from instruction content.


## 15. Evidence ownership and recurring architecture audit

### 15.1 Research-branch steward

The Governance Queue Steward owns the research branch `research/signal-fusion-pixel-mapping` for synthetic, mathematical, formal/derivational, and simulated claims. Preserve definitions, derivations, assumptions, proof steps, exact revisions, seeds, generated inputs, raw outputs, uncertainty, limits, and falsifiers. Use DEFINITION, DERIVATION, UNIT_VERIFICATION, and SIMULATION labels as applicable. These records are not automatically external literature claims, local empirical game evidence, or replications.

### 15.2 Product-module builders

Morning and Afternoon are the two product-module builders. Each run should ingest one relevant complete full-text arXiv-hosted paper or white paper when one is available. Inspect the full paper, not only abstract/snippet. Record arXiv ID/version/date, title/authors, full-text URL, retrieval date, venue and publication/peer-review status, DOI if available, methods, datasets, metrics, exact claims, assumptions, limitations, and project relevance. ArXiv hosting alone does not establish peer review or publication. If no qualifying full text is available, record the search scope and proceed with the selected task.

Each module builder appends source claims to the source-intake ledger and project-specific interpretations to the adaptations ledger. Only claims passing the documented promotion gate may enter the promoted-claims ledger. Keep source, adaptation, and promotion records distinct and linked by stable IDs. Literature support in the paper's domain does not validate transfer to this product/game/bridge.

### 15.3 Ledger taxonomy and promotion gate

Maintain distinct source/intake, adaptations, and promoted-claims ledgers. Promotion requires complete provenance and inspectable full text; accurate venue/peer-review status; explicit claim scope; methods and limitations; counterevidence/falsifiers; project-specific derivation for adaptations; and a passed, predeclared acceptance/evaluation gate. No promotion based solely on abstracts, publication prestige, citation count, plausibility, agent consensus, or simulation.

### 15.4 Architecture-overhead audit on every turn

Each run performs and records a lightweight architecture audit over the whole pipeline, not only the edited file: source capture/adapters, normalization, timestamp/provenance, feature extraction/fusion, uncertainty/abstention, policy/authorization, queue/scheduler, bridge boundary, user/device boundary, observability, logging, and recovery. Examine duplication, unnecessary stages/hops/copies, repeated work, resource and latency cost, synchronization, coupling, game-specific divergence, failure/retry/concurrency behavior, and test/maintenance burden. Distinguish measured results from structural inference. Without a baseline, record a measurement task, not a performance claim. Never weaken safety or remove capability to reduce overhead.
