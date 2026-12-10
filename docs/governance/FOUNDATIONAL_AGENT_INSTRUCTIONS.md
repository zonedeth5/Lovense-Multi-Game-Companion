# Foundational Agent Instructions — Local Multi-Game Companion

**Version:** 1.0  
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
